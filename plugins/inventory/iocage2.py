# Copyright (c) 2026 Vladimir Botka <vbotka@gmail.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

DOCUMENTATION = r"""
name: iocage2
short_description: Native libzfs and iocage_lib C(iocage) inventory source
version_added: 1.0.0
author:
  - Vladimir Botka (@vbotka)
requirements:
  - Python (configured or discovered by Ansible) with C(py-iocage) and
    C(py-libzfs) installed on the target host.
description:
  - Get inventory hosts from the iocage jail manager running on O(host)
    using native C(libzfs), C(iocage_lib), and FreeBSD C(libc) C(jail_get(2))
    bindings without invoking external binaries on the target host.
  - Uses the Python interpreter configured or discovered by Ansible
    (C(ansible_python_interpreter), C(interpreter_python), or
    C(INTERPRETER_PYTHON_FALLBACK)).
  - By default, O(host) is V(localhost). If O(host) is not V(localhost),
    the control node connects via SSH/sudo.
  - Uses a configuration file ending in C(iocage2.yml) or C(iocage2.yaml).
extends_documentation_fragment:
  - ansible.builtin.constructed
  - ansible.builtin.inventory_cache
options:
  plugin:
    description: Name of this plugin. Must be V(vbotka.freebsd.iocage2).
    required: true
    choices: ['vbotka.freebsd.iocage2']
    type: str
  host:
    description: The IP/hostname of the iocage target host.
    type: str
    default: localhost
  user:
    description: User account to connect to O(host) over SSH.
    type: str
  sudo:
    description: Enable execution as root on the target node.
    type: bool
    default: false
  sudo_preserve_env:
    description: Preserve environment if O(sudo) is enabled.
    type: bool
    default: false
  get_properties:
    description:
      - Get jails' properties. Creates dictionary C(iocage_properties) for each added host.
    type: bool
    default: false
  env:
    description: User's environment on O(host).
    type: dict
    default: {}
  hooks_results:
    description:
      - List of paths to files inside jails to read remotely.
    type: list
    elements: path
  inventory_hostname_tag:
    description:
      - Tag name in C(iocage properties notes) containing the jail alias.
    type: str
  inventory_hostname_required:
    description:
      - Requires O(inventory_hostname_tag) to be present on all jails.
    type: bool
    default: false
"""

EXAMPLES = r"""
---
# Remote execution over SSH with sudo
plugin: vbotka.freebsd.iocage2
host: 10.1.0.73
user: admin
sudo: true
get_properties: true
hooks_results:
  - /var/db/dhclient-hook.address.epair0b
compose:
  ansible_host: iocage_ip4
groups:
  test: inventory_hostname.startswith('test')
keyed_groups:
  - prefix: release
    key: iocage_release
  - prefix: state
    key: iocage_state
"""

import base64
import json
import os
import re
import shlex
import shutil
import subprocess
import sys

from ansible import constants as C
from ansible.errors import AnsibleError, AnsibleParserError
from ansible.module_utils.common.text.converters import to_text
from ansible.plugins.inventory import BaseInventoryPlugin, Cacheable, Constructable

DISCOVERY_MODES = frozenset(
    {"auto", "auto_silent", "auto_legacy", "auto_legacy_silent"}
)

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# INLINED REMOTE ENGINE (zero external binaries: libzfs + iocage_lib + libc)
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
REMOTE_ENGINE_CODE = r"""
import base64
import ctypes
import ctypes.util
import errno
import json
import os
import sys
import traceback
from pathlib import Path

TRUTHY_VALUES = frozenset({"1", "yes", "true", "on"})
UNMOUNTABLE_MOUNTPOINTS = frozenset({"", "-", "none", "legacy", "readonly"})
IOC_PROP_PREFIX = "org.freebsd.ioc:"
MAXHOSTNAMELEN = 256
MAXPATHLEN = 1024


class _Iovec(ctypes.Structure):
    _fields_ = [
        ("iov_base", ctypes.c_void_p),
        ("iov_len", ctypes.c_size_t),
    ]


def is_truthy(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in TRUTHY_VALUES


def is_local_or_received(libzfs, prop, dataset_name):
    source = getattr(prop, "source", None)
    if source is None:
        return True
    prop_source_enum = getattr(libzfs, "PropertySource", None)
    if prop_source_enum is not None and isinstance(source, prop_source_enum):
        return source in (
            prop_source_enum.LOCAL,
            prop_source_enum.RECEIVED,
        )
    source_str = str(source).strip().lower()
    return source_str in ("local", "received", "$recvd", dataset_name.lower())


def get_running_jails(warnings):
    by_name = {}
    by_path = {}

    libc_name = ctypes.util.find_library("c") or "libc.so.7"
    try:
        libc = ctypes.CDLL(libc_name, use_errno=True)
        jail_get = libc.jail_get
    except (OSError, AttributeError) as exc:
        warnings.append(f"failed to load jail_get(2): {exc}")
        return by_name, by_path

    jail_get.argtypes = [ctypes.POINTER(_Iovec), ctypes.c_uint, ctypes.c_int]
    jail_get.restype = ctypes.c_int

    key_lastjid = ctypes.create_string_buffer(b"lastjid")
    key_name = ctypes.create_string_buffer(b"name")
    key_path = ctypes.create_string_buffer(b"path")

    val_lastjid = ctypes.c_int(0)
    val_name = ctypes.create_string_buffer(MAXHOSTNAMELEN)
    val_path = ctypes.create_string_buffer(MAXPATHLEN)

    iov = (_Iovec * 6)(
        _Iovec(ctypes.addressof(key_lastjid), len(key_lastjid)),
        _Iovec(ctypes.addressof(val_lastjid), ctypes.sizeof(val_lastjid)),
        _Iovec(ctypes.addressof(key_name), len(key_name)),
        _Iovec(ctypes.addressof(val_name), len(val_name)),
        _Iovec(ctypes.addressof(key_path), len(key_path)),
        _Iovec(ctypes.addressof(val_path), len(val_path)),
    )

    while True:
        ctypes.memset(val_name, 0, len(val_name))
        ctypes.memset(val_path, 0, len(val_path))
        ctypes.set_errno(0)

        jid = jail_get(iov, 6, 0)
        if jid < 0:
            err = ctypes.get_errno()
            if err != errno.ENOENT:
                warnings.append(f"jail_get(2) failed: {os.strerror(err)}")
            break

        jid_str = str(jid)
        name = val_name.value.decode("utf-8", errors="replace")
        path = val_path.value.decode("utf-8", errors="replace")

        if name:
            by_name[name] = jid_str
        if path:
            by_path[os.path.normpath(path)] = jid_str

        val_lastjid.value = jid

    return by_name, by_path


def get_active_pool(libzfs, ioc_json_mod, zfs, warnings):
    pools = list(zfs.pools)

    # 1. Preferred: org.freebsd.ioc:active=yes set locally/received on pool
    try:
        for pool in pools:
            prop = pool.root_dataset.properties.get(f"{IOC_PROP_PREFIX}active")
            if prop is None:
                continue
            if prop.value == "yes" and is_local_or_received(libzfs, prop, pool.name):
                return str(pool.name)
    except libzfs.ZFSException as exc:
        warnings.append(f"libzfs active pool property check failed: {exc}")

    # 2. Fallback: iocage_lib
    try:
        pool = ioc_json_mod.IOCJson(silent=True).json_get_value("pool")
        if pool:
            return str(pool)
    except (Exception, SystemExit) as exc:
        warnings.append(f"iocage_lib pool lookup failed: {exc}")

    # 3. Last resort: first pool containing an <pool>/iocage dataset
    for pool in pools:
        try:
            zfs.get_dataset(f"{pool.name}/iocage")
            return str(pool.name)
        except libzfs.ZFSException:
            continue

    return None


def load_jail_config(ioc_json_mod, mountpoint, mounted, warnings):
    if not mounted or not mountpoint or mountpoint in UNMOUNTABLE_MOUNTPOINTS:
        return {}

    norm_mp = os.path.normpath(mountpoint)
    try:
        ioc_conf = ioc_json_mod.IOCJson(
            location=norm_mp,
            checking_datasets=False,
            silent=True,
        )
        conf, _ = ioc_conf.json_load()
        if isinstance(conf, dict):
            return conf
    except (Exception, SystemExit) as exc:
        warnings.append(
            f"IOCJson failed for {norm_mp} ({exc}); falling back to config.json"
        )

    config_file = Path(norm_mp) / "config.json"
    if not config_file.is_file():
        return {}

    try:
        with config_file.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError) as exc:
        warnings.append(f"failed to read {config_file}: {exc}")
        return {}


def read_hooks(mountpoint, mounted, hooks_results):
    if not hooks_results:
        return None
    if not mounted or not mountpoint or mountpoint in UNMOUNTABLE_MOUNTPOINTS:
        return ["-"] * len(hooks_results)

    root_dir = Path(os.path.normpath(mountpoint)) / "root"
    values = []
    for hook in hooks_results:
        hook_file = root_dir / str(hook).lstrip("/")
        try:
            values.append(hook_file.read_text(encoding="utf-8", errors="replace").strip())
        except OSError:
            values.append("-")
    return values


def resolve_template(all_props, origin_str):
    for key in ("source_template", "cloned_from"):
        val = all_props.get(key)
        if val and str(val).strip().lower() not in (
            "none", "", "-", "null", "false", "0", "1", "true"
        ):
            return str(val).strip()

    if "/iocage/templates/" in origin_str:
        return origin_str.split("/iocage/templates/", 1)[1].split("@", 1)[0]
    if "/iocage/jails/" in origin_str:
        return origin_str.split("/iocage/jails/", 1)[1].split("@", 1)[0]

    notes_val = str(all_props.get("notes", "")).strip()
    if "template=" in notes_val:
        tags = dict(
            tag.split("=", 1) for tag in notes_val.split() if "=" in tag
        )
        if "template" in tags:
            return tags["template"]

    return "-"


def main():
    warnings = []
    cfg = {}
    if len(sys.argv) > 1 and sys.argv[1]:
        cfg = json.loads(base64.b64decode(sys.argv[1]).decode("utf-8"))
    hooks_results = cfg.get("hooks_results") or []

    try:
        import libzfs
        from iocage_lib import ioc_json as ioc_json_mod

        with libzfs.ZFS() as zfs:
            pool_name = get_active_pool(libzfs, ioc_json_mod, zfs, warnings)
            if not pool_name:
                print(json.dumps({"pool": None, "jails": {}, "warnings": warnings}))
                return

            try:
                jails_ds = zfs.get_dataset(f"{pool_name}/iocage/jails")
            except libzfs.ZFSException:
                print(json.dumps({"pool": pool_name, "jails": {}, "warnings": warnings}))
                return

            running_by_name, running_by_path = get_running_jails(warnings)
            jails_map = {}

            for child in jails_ds.children:
                if child.type != libzfs.DatasetType.FILESYSTEM:
                    continue

                ds_name = str(child.name)
                name = ds_name.rsplit("/", 1)[-1]
                if not name or name in ("jails", "templates", "+"):
                    continue

                props = child.properties
                mounted_prop = props.get("mounted")
                mounted = mounted_prop is not None and mounted_prop.value == "yes"

                mp = child.mountpoint
                if mp is None:
                    mp_prop = props.get("mountpoint")
                    if mp_prop is not None:
                        mp = mp_prop.value
                mp = str(mp) if mp is not None else None

                zfs_ioc_props = {}
                for prop_name, prop_obj in props.items():
                    if not prop_name.startswith(IOC_PROP_PREFIX):
                        continue
                    if is_local_or_received(libzfs, prop_obj, ds_name):
                        key = prop_name[len(IOC_PROP_PREFIX):]
                        zfs_ioc_props[key] = str(prop_obj.value)

                config_data = load_jail_config(ioc_json_mod, mp, mounted, warnings)
                all_props = {**zfs_ioc_props, **config_data}

                origin_prop = props.get("origin")
                origin_str = str(origin_prop.value) if origin_prop is not None else ""
                tpl = resolve_template(all_props, origin_str)

                uuid = str(all_props.get("host_hostuuid") or name)
                ioc_kernel_name = f"ioc-{name.replace('.', '_')}"
                ioc_kernel_uuid = f"ioc-{uuid.replace('.', '_')}"
                root_p = None
                if mp and mp not in UNMOUNTABLE_MOUNTPOINTS:
                    root_p = os.path.normpath(os.path.join(mp, "root"))

                jid = running_by_name.get(ioc_kernel_name)
                if jid is None:
                    jid = running_by_name.get(ioc_kernel_uuid)
                if jid is None:
                    jid = running_by_name.get(name)
                if jid is None:
                    jid = running_by_name.get(uuid)
                if jid is None and root_p:
                    jid = running_by_path.get(root_p)

                is_running = jid is not None
                state_str = "up" if is_running else "down"
                jid_str = jid if is_running else "None"

                boot = "on" if is_truthy(all_props.get("boot", "0")) else "off"
                base = "yes" if is_truthy(all_props.get("basejail", "0")) else "no"

                raw_type = all_props.get("type", "jail")
                if str(raw_type).lower() in ("filesystem", "none", "", "-"):
                    jail_type = "jail"
                else:
                    jail_type = str(raw_type)

                raw_ip6 = str(all_props.get("ip6_addr", "-")).strip()
                if raw_ip6.lower() in ("none", "none,none", "", "null"):
                    clean_ip6 = "-"
                else:
                    clean_ip6 = raw_ip6

                all_props["state"] = state_str
                all_props["boot"] = "1" if boot == "on" else "0"
                all_props["type"] = jail_type

                entry = {
                    "jid": jid_str,
                    "boot": boot,
                    "state": state_str,
                    "type": jail_type,
                    "release": str(all_props.get("release", "-")),
                    "raw_ip4": str(all_props.get("ip4_addr", "-")),
                    "ip6": clean_ip6,
                    "template": tpl,
                    "basejail": base,
                    "properties": {str(k): str(v) for k, v in all_props.items()},
                }

                hooks = read_hooks(mp, mounted, hooks_results)
                if hooks is not None:
                    entry["hooks"] = hooks

                jails_map[name] = entry

        print(json.dumps({"pool": pool_name, "jails": jails_map, "warnings": warnings}))
    except ImportError as exc:
        print(json.dumps({
            "error": f"Failed to import required libraries on target host: {exc}"
        }))
    except Exception as exc:
        print(json.dumps({
            "error": f"Remote engine exception: {exc}\n{traceback.format_exc()}"
        }))


if __name__ == "__main__":
    main()
"""


def _parse_ip4(ip4_str, default_ifc="dhcp"):
    """Format IPv4 address into the standard iocage_ip4_dict structure."""
    iocage_ip4_dict = {"ip4": [], "msg": ""}
    if not ip4_str or ip4_str in ("-", "none", "DHCP"):
        return iocage_ip4_dict

    for item in ip4_str.split(","):
        if re.match(r"^[\w.:-]+\|(?:[0-9]{1,3}\.){3}[0-9]{1,3}.*$", item):
            parts = re.split(r"\||/", item)
            if len(parts) == 3:
                iocage_ip4_dict["ip4"].append(
                    {"ifc": parts[0], "ip": parts[1], "mask": parts[2]}
                )
            else:
                iocage_ip4_dict["ip4"].append(
                    {"ifc": parts[0], "ip": parts[1], "mask": "-"}
                )
        else:
            clean_ip = item.strip()
            if re.match(r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$", clean_ip):
                iocage_ip4_dict["ip4"].append(
                    {"ifc": default_ifc, "ip": clean_ip, "mask": "-"}
                )
            else:
                iocage_ip4_dict["msg"] += item
    return iocage_ip4_dict


class InventoryModule(BaseInventoryPlugin, Constructable, Cacheable):
    NAME = "vbotka.freebsd.iocage2"

    def verify_file(self, path):
        valid = False
        if super().verify_file(path):
            if path.endswith(("iocage2.yaml", "iocage2.yml")):
                valid = True
            else:
                self.display.vvv(
                    "Skipping due to inventory source not ending in "
                    '"iocage2.yaml" nor "iocage2.yml"'
                )
        return valid

    def parse(self, inventory, loader, path, cache=True):
        super().parse(inventory, loader, path)

        self._read_config_data(path)
        cache_key = self.get_cache_key(path)

        user_cache_setting = self.get_option("cache")
        attempt_to_read_cache = user_cache_setting and cache
        cache_needs_update = user_cache_setting and not cache

        if attempt_to_read_cache:
            try:
                results = self._cache[cache_key]
            except KeyError:
                cache_needs_update = True

        if not attempt_to_read_cache or cache_needs_update:
            results = self.get_inventory(path)

        if cache_needs_update:
            self._cache[cache_key] = results

        self.populate(results)

    def _get_python_config(self, host):
        """Read Ansible's configured Python interpreter and fallback list."""
        host_vars = {}
        all_group = self.inventory.groups.get("all")
        if all_group is not None:
            host_vars.update(all_group.get_vars())
        host_obj = self.inventory.get_host(host)
        if host_obj is not None:
            host_vars.update(host_obj.get_vars())

        interpreter = C.config.get_config_value(
            "INTERPRETER_PYTHON", variables=host_vars
        )
        fallbacks = (
            C.config.get_config_value("INTERPRETER_PYTHON_FALLBACK")
            or ["python3"]
        )
        return interpreter, list(fallbacks)

    def _build_remote_cmd(self, python_exec, b64_cfg):
        host = self.get_option("host")
        user = self.get_option("user")
        sudo = self.get_option("sudo")
        sudo_preserve_env = self.get_option("sudo_preserve_env")
        env = self.get_option("env")

        interpreter, fallbacks = self._get_python_config(host)
        my_env = os.environ.copy()
        cmd_list = []

        if host == "localhost":
            my_env.update({str(k): str(v) for k, v in env.items()})
            if not interpreter or interpreter in DISCOVERY_MODES:
                search_path = my_env.get("PATH")
                discovered = None
                for candidate in fallbacks:
                    found = shutil.which(candidate, path=search_path)
                    if found:
                        discovered = found
                        break
                interpreter = discovered or sys.executable
                self.display.vvv(
                    f"iocage2: discovered local Python interpreter: {interpreter}"
                )

            if sudo:
                cmd_list.extend(["sudo", "-n"])
                if sudo_preserve_env:
                    cmd_list.append("--preserve-env")
            cmd_list.extend([interpreter, "-c", python_exec, b64_cfg])
            return cmd_list, my_env

        target = f"{user}@{host}" if user else host
        cmd_list.extend(["ssh", target])

        env_prefix = []
        if env:
            env_prefix.append("env")
            env_prefix.extend(
                f"{k}={shlex.quote(str(v))}" for k, v in env.items()
            )

        sudo_prefix = []
        if sudo:
            sudo_prefix.extend(["sudo", "-n"])
            if sudo_preserve_env:
                sudo_prefix.append("--preserve-env")

        if interpreter and interpreter not in DISCOVERY_MODES:
            remote_cmd = [
                *env_prefix,
                *sudo_prefix,
                shlex.quote(interpreter),
                "-c",
                shlex.quote(python_exec),
                b64_cfg,
            ]
        else:
            candidates = " ".join(shlex.quote(c) for c in fallbacks)
            exec_prefix = " ".join(sudo_prefix)
            if exec_prefix:
                exec_cmd = f'exec {exec_prefix} "$_py" -c "$1" "$2"'
            else:
                exec_cmd = 'exec "$_py" -c "$1" "$2"'

            discover_script = (
                f"for _p in {candidates}; do "
                '_py=$(command -v "$_p" 2>/dev/null) && break; '
                "done; "
                '[ -n "$_py" ] || { '
                'echo "No Python interpreter found on target host" >&2; '
                "exit 127; }; "
                f"{exec_cmd}"
            )
            remote_cmd = [
                *env_prefix,
                "/bin/sh",
                "-c",
                shlex.quote(discover_script),
                "_",
                shlex.quote(python_exec),
                b64_cfg,
            ]

        cmd_list.append(" ".join(remote_cmd))
        return cmd_list, my_env

    def get_inventory(self, path):
        host = self.get_option("host")
        get_properties = self.get_option("get_properties")
        hooks_results = self.get_option("hooks_results") or []
        inventory_hostname_tag = self.get_option("inventory_hostname_tag")
        inventory_hostname_required = self.get_option(
            "inventory_hostname_required"
        )

        b64_code = base64.b64encode(
            REMOTE_ENGINE_CODE.encode("utf-8")
        ).decode("ascii")
        b64_cfg = base64.b64encode(
            json.dumps({"hooks_results": hooks_results}).encode("utf-8")
        ).decode("ascii")
        python_exec = (
            "import base64; "
            f'exec(base64.b64decode("{b64_code}").decode("utf-8"), '
            '{"__name__": "__main__"})'
        )

        cmd_list, my_env = self._build_remote_cmd(python_exec, b64_cfg)

        t_stdout = ""
        t_stderr = ""
        try:
            proc = subprocess.run(
                cmd_list,
                capture_output=True,
                env=my_env,
                check=False,
            )
            t_stdout = to_text(
                proc.stdout, errors="surrogate_or_strict"
            ).strip()
            t_stderr = to_text(
                proc.stderr, errors="surrogate_or_strict"
            ).strip()

            if proc.returncode != 0:
                raise AnsibleError(
                    f"Failed to run inventory engine (rc={proc.returncode}).\n"
                    f"Command: {' '.join(cmd_list)}\nStderr: {t_stderr}"
                )

            if not t_stdout:
                raise AnsibleError(
                    "Inventory engine returned empty output.\n"
                    f"Command: {' '.join(cmd_list)}\nStderr: {t_stderr}"
                )

            remote_data = json.loads(t_stdout)
            if "error" in remote_data:
                raise AnsibleError(
                    f"Inventory engine error: {remote_data['error']}"
                )
        except json.JSONDecodeError as exc:
            raise AnsibleError(
                f"Invalid JSON received from inventory engine: {exc}\n"
                f"Raw output: {t_stdout}\nStderr: {t_stderr}"
            ) from exc
        except AnsibleError:
            raise
        except Exception as exc:
            raise AnsibleParserError(
                f"Failed to execute inventory engine on {host}: {exc}"
            ) from exc

        for warning in remote_data.get("warnings", []):
            self.display.warning(f"iocage2 ({host}): {warning}")

        results = {"_meta": {"hostvars": {}}}
        jails_raw = remote_data.get("jails", {})

        for jail_name, info in jails_raw.items():
            ip4_dict = _parse_ip4(info["raw_ip4"])
            clean_ip4 = (
                ",".join(d["ip"] for d in ip4_dict["ip4"])
                if ip4_dict["ip4"]
                else "-"
            )

            host_entry = {
                "iocage_jid": info["jid"],
                "iocage_boot": info["boot"],
                "iocage_state": info["state"],
                "iocage_type": info["type"],
                "iocage_release": info["release"],
                "iocage_ip4_dict": ip4_dict,
                "iocage_ip4": clean_ip4,
                "iocage_ip6": info["ip6"],
                "iocage_template": info["template"],
                "iocage_basejail": info["basejail"],
            }

            if get_properties:
                host_entry["iocage_properties"] = info["properties"]

            if hooks_results and "hooks" in info:
                iocage_hooks = info["hooks"]
                host_entry["iocage_hooks"] = iocage_hooks

                if host_entry["iocage_ip4"] in ("-", "none", "DHCP"):
                    for idx, hook_res in enumerate(iocage_hooks):
                        if hook_res and hook_res != "-":
                            hook_def = hooks_results[idx]
                            match = re.search(
                                r"dhclient-hook\.address\.([a-zA-Z0-9._-]+)",
                                hook_def,
                            )
                            default_ifc = match.group(1) if match else "dhcp"
                            parsed_hook_ip = _parse_ip4(
                                hook_res, default_ifc=default_ifc
                            )
                            if parsed_hook_ip["ip4"]:
                                host_entry["iocage_ip4_dict"] = parsed_hook_ip
                                host_entry["iocage_ip4"] = ",".join(
                                    d["ip"] for d in parsed_hook_ip["ip4"]
                                )
                                break

            results["_meta"]["hostvars"][jail_name] = host_entry

        if inventory_hostname_tag:
            if not get_properties:
                raise AnsibleError(
                    "Jail properties are needed to use inventory_hostname_tag. "
                    "Enable get_properties"
                )
            update = {}
            for hostname, host_vars in results["_meta"]["hostvars"].items():
                notes_str = host_vars.get("iocage_properties", {}).get(
                    "notes", ""
                )
                tags = dict(
                    tag.split("=", 1) for tag in notes_str.split() if "=" in tag
                )
                if inventory_hostname_tag in tags:
                    update[hostname] = tags[inventory_hostname_tag]
                elif inventory_hostname_required:
                    raise AnsibleError(
                        f"Mandatory tag {inventory_hostname_tag!r} is missing "
                        "in the properties notes."
                    )
            for hostname, alias in update.items():
                results["_meta"]["hostvars"][alias] = (
                    results["_meta"]["hostvars"].pop(hostname)
                )

        return results

    def populate(self, results):
        strict = self.get_option("strict")

        for hostname, host_vars in results["_meta"]["hostvars"].items():
            self.inventory.add_host(hostname, group="all")
            for var, value in host_vars.items():
                self.inventory.set_variable(hostname, var, value)
            self._set_composite_vars(
                self.get_option("compose"), host_vars, hostname, strict=strict
            )
            self._add_host_to_composed_groups(
                self.get_option("groups"), host_vars, hostname, strict=strict
            )
            self._add_host_to_keyed_groups(
                self.get_option("keyed_groups"),
                host_vars,
                hostname,
                strict=strict,
            )
