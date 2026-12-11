# Copyright (c) 2024 Vladimir Botka <vbotka@gmail.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

DOCUMENTATION = r"""
name: iocage
short_description: iocage inventory source
version_added: 10.2.0
author:
  - Vladimir Botka (@vbotka)
requirements:
  - iocage >= 1.8
description:
  - Get inventory hosts from the C(iocage) jail manager running on O(host).
  - By default, O(host) is V(localhost). If O(host) is not V(localhost) it is expected that the user running Ansible on the
    controller can connect to the O(host) account O(user) with SSH non-interactively and execute the command C(iocage list).
  - Uses a configuration file as an inventory source, it must end in C(.iocage.yml) or C(.iocage.yaml).
extends_documentation_fragment:
  - ansible.builtin.constructed
  - ansible.builtin.inventory_cache
options:
  plugin:
    description:
      - The name of this plugin, it should always be set to V(community.general.iocage) for this plugin to recognize it as
        its own.
    required: true
    choices: ['community.general.iocage']
    type: str
  host:
    description: The IP/hostname of the C(iocage) host.
    type: str
    default: localhost
  user:
    description:
      - C(iocage) user. It is expected that the O(user) is able to connect to the O(host) with SSH and execute the command
        C(iocage list). This option is not required if O(host=localhost) or if configured via SSH config.
    type: str
  sudo:
    description:
      - Enable execution as root.
      - This requires passwordless sudo of the command C(iocage list*).
    type: bool
    default: false
    version_added: 10.3.0
  sudo_preserve_env:
    description:
      - Preserve environment if O(sudo) is enabled.
      - This requires C(SETENV) sudoers tag.
    type: bool
    default: false
    version_added: 10.3.0
  get_properties:
    description:
      - Get jails' properties. Creates dictionary C(iocage_properties) for each added host.
    type: bool
    default: false
  env:
    description:
      - O(user)'s environment on O(host).
      - Enable O(sudo_preserve_env) if O(sudo) is enabled.
    type: dict
    default: {}
  hooks_results:
    description:
      - List of paths to the files in a jail.
      - Content of the files is stored in the items of the list C(iocage_hooks).
      - If a file is not available the item keeps the dash character C(-).
      - The variable C(iocage_hooks) is not created if O(hooks_results) is empty.
    type: list
    elements: path
    version_added: 10.4.0
  inventory_hostname_tag:
    description:
      - The name of the tag in the C(iocage properties notes) that contains the jails alias.
      - By default, the C(iocage list -l) column C(NAME) is used to name the jail.
      - This option requires the notes format C("t1=v1 t2=v2 ...").
      - The option O(get_properties) must be enabled.
    type: str
    version_added: 11.0.0
  inventory_hostname_required:
    description:
      - If enabled, the tag declared in O(inventory_hostname_tag) is required.
    type: bool
    default: false
    version_added: 11.0.0
notes:
  - You might want to test the command C(ssh user@host iocage list -l) on the controller before using this inventory plugin
    with O(user) specified and with O(host) other than V(localhost).
  - If you run this inventory plugin on V(localhost) C(ssh) is not used. In this case, test the command C(iocage list -l).
  - This inventory plugin creates variables C(iocage_*) for each added host.
  - The values of these variables are collected from the output of the command C(iocage list -l).
  - The names of these variables correspond to the output columns (including C(iocage_name)).
  - The column C(NAME) is used to name the added host unless O(inventory_hostname_tag) overrides it.
  - The option O(hooks_results) expects the C(poolname) of a jail is mounted to C(/poolname). For example, if you activate
    the pool C(iocage) this plugin expects to find the O(hooks_results) items in the path C(/iocage/iocage/jails/<name>/root).
    If you mount the C(poolname) to a different path the easiest remedy is to create a symlink.
"""

EXAMPLES = r"""
---
# file name must end with iocage.yaml or iocage.yml
plugin: community.general.iocage
host: 10.1.0.73
user: admin

---
# user is not required if iocage is running on localhost (default)
plugin: community.general.iocage

---
# run cryptography without legacy algorithms
plugin: community.general.iocage
host: 10.1.0.73
user: admin
env:
  CRYPTOGRAPHY_OPENSSL_NO_LEGACY: 1

---
# execute as root
# sudoers example 'admin ALL=(ALL) NOPASSWD:SETENV: /usr/local/bin/iocage list*'
plugin: community.general.iocage
host: 10.1.0.73
user: admin
sudo: true
sudo_preserve_env: true
env:
  CRYPTOGRAPHY_OPENSSL_NO_LEGACY: 1

---
# enable cache
plugin: community.general.iocage
host: 10.1.0.73
user: admin
env:
  CRYPTOGRAPHY_OPENSSL_NO_LEGACY: 1
cache: true

---
# see inventory plugin ansible.builtin.constructed
plugin: community.general.iocage
host: 10.1.0.73
user: admin
env:
  CRYPTOGRAPHY_OPENSSL_NO_LEGACY: 1
cache: true
strict: false
compose:
  ansible_host: iocage_ip4
  release: iocage_release | split('-') | first
groups:
  test: inventory_hostname.startswith('test')
keyed_groups:
  - prefix: distro
    key: iocage_release
  - prefix: state
    key: iocage_state

---
# Read the file /var/db/dhclient-hook.address.epair0b in the jails and use it as ansible_host
plugin: community.general.iocage
host: 10.1.0.73
user: admin
hooks_results:
  - /var/db/dhclient-hook.address.epair0b
compose:
  ansible_host: iocage_hooks.0
groups:
  test: inventory_hostname.startswith('test')
"""

from concurrent.futures import ThreadPoolExecutor
import os
import posixpath
import re
import shlex
import subprocess

from ansible.errors import AnsibleError, AnsibleParserError
from ansible.module_utils.common.text.converters import to_native, to_text
from ansible.plugins.inventory import BaseInventoryPlugin, Cacheable, Constructable

_IP4_RE = re.compile(r"^([^|]+)\|((?:\d{1,3}\.){3}\d{1,3})(?:/([^/\s]+))?(?:\s+.*)?$")
_HEADER_SEP_RE = re.compile(r"^\+[=+]+\+$")


def _parse_ip4(ip4):
    """Return dictionary iocage_ip4_dict: {'ip4': [...], 'msg': ''}.
    If an item matches ifc|IP or ifc|CIDR, parse ifc, ip, and mask.
    Otherwise, preserve item in msg.
    """
    ip4_list = []
    msg_parts = []

    for raw_item in ip4.split(","):
        item = raw_item.strip()
        if not item:
            continue
        match = _IP4_RE.match(item)
        if match:
            ifc, ip, mask = match.groups()
            ip4_list.append({"ifc": ifc, "ip": ip, "mask": mask or "-"})
        else:
            msg_parts.append(item)

    return {"ip4": ip4_list, "msg": ",".join(msg_parts)}


def _join_wrapped_cells(raw_cells, col_width):
    """Reconstruct a texttable cell value that may span multiple wrapped lines."""
    result = ""
    prev_hard_wrap = False

    for raw in raw_cells:
        stripped = raw.strip()
        if not stripped:
            continue
        if not result:
            result = stripped
        elif prev_hard_wrap or result.endswith((",", "|", "/", "-")):
            result += stripped
        else:
            result += f" {stripped}"

        # texttable pads 1 space on each side; a line reaching col_width - 2 indicates a mid-token wrap
        prev_hard_wrap = len(raw.rstrip()) >= (col_width - 2)

    return result


class InventoryModule(BaseInventoryPlugin, Constructable, Cacheable):
    """Host inventory parser for ansible using iocage as source."""

    NAME = "community.general.iocage"
    IOCAGE = "/usr/local/bin/iocage"

    def verify_file(self, path):
        if not super().verify_file(path):
            return False
        if path.endswith(("iocage.yaml", "iocage.yml")):
            return True
        self.display.vvv('Skipping due to inventory source not ending in "iocage.yaml" nor "iocage.yml"')
        return False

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

    def _build_exec_context(self):
        host = self.get_option("host")
        user = self.get_option("user")
        env = self.get_option("env")
        sudo = self.get_option("sudo")
        sudo_preserve_env = self.get_option("sudo_preserve_env")

        if sudo_preserve_env and not sudo:
            self.display.warning("sudo_preserve_env is enabled without sudo; ignoring sudo_preserve_env.")

        proc_env = os.environ.copy()
        is_remote = host != "localhost"

        if not is_remote:
            base_cmd = []
            proc_env.update({str(k): str(v) for k, v in env.items()})
        else:
            target = f"{user}@{host}" if user else host
            base_cmd = ["ssh", target]
            if env:
                # Use `env` so variable assignment works in both POSIX shells and csh/tcsh
                base_cmd.append("env")
                base_cmd.extend(shlex.quote(f"{k}={v}") for k, v in env.items())

        return {
            "base_cmd": base_cmd,
            "proc_env": proc_env,
            "is_remote": is_remote,
            "sudo": sudo,
            "sudo_preserve_env": sudo_preserve_env,
        }

    def _exec(self, ctx, args, use_sudo=False, check=True):
        cmd_args = []
        if use_sudo and ctx["sudo"]:
            cmd_args.append("sudo")
            if ctx["sudo_preserve_env"]:
                cmd_args.append("--preserve-env")
        cmd_args.extend(args)

        if ctx["is_remote"]:
            cmd = ctx["base_cmd"] + [shlex.quote(arg) for arg in cmd_args]
        else:
            cmd = ctx["base_cmd"] + cmd_args

        try:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=ctx["proc_env"],
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as e:
            raise AnsibleError(f"Failed to run cmd={cmd}: {e}") from e

        if proc.returncode != 0:
            if check:
                raise AnsibleError(
                    f"Failed to run cmd={cmd}, rc={proc.returncode}, stderr={to_native(proc.stderr)}"
                )
            return proc.returncode, ""

        try:
            stdout = to_text(proc.stdout, errors="surrogate_or_strict")
        except UnicodeError as e:
            raise AnsibleError(f"Invalid (non unicode) input returned: {e}") from e

        return proc.returncode, stdout

    def get_inventory(self, path):
        get_properties = self.get_option("get_properties")
        hooks_results = self.get_option("hooks_results")
        inventory_hostname_tag = self.get_option("inventory_hostname_tag")
        inventory_hostname_required = self.get_option("inventory_hostname_required")

        # Validate option combinations before running external commands
        if inventory_hostname_tag and not get_properties:
            raise AnsibleParserError(
                "Jail properties are needed to use inventory_hostname_tag. Enable get_properties."
            )
        if inventory_hostname_required and not inventory_hostname_tag:
            raise AnsibleParserError(
                "inventory_hostname_required requires inventory_hostname_tag to be configured."
            )

        ctx = self._build_exec_context()

        try:
            _rc, t_stdout = self._exec(ctx, [self.IOCAGE, "list", "--long"], use_sudo=True)
        except AnsibleError as e:
            raise AnsibleParserError(f"Failed to parse {to_native(path)}: {e}") from e

        results = {"_meta": {"hostvars": {}}}
        self.get_jails(t_stdout, results)

        hostnames = list(results["_meta"]["hostvars"].keys())
        if not hostnames:
            return results

        # Keep SSH concurrency bounded under OpenSSH's default MaxStartups (10)
        max_workers = min(4 if ctx["is_remote"] else 8, len(hostnames))

        if get_properties:
            def _fetch_props(hostname):
                _rc, prop_stdout = self._exec(ctx, [self.IOCAGE, "get", "--all", hostname])
                return hostname, prop_stdout

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                for hostname, prop_stdout in executor.map(_fetch_props, hostnames):
                    self.get_properties(prop_stdout, results, hostname)

        if hooks_results:
            _rc, pool_stdout = self._exec(ctx, [self.IOCAGE, "get", "--pool"])
            iocage_pool = pool_stdout.strip()
            if not iocage_pool:
                raise AnsibleError("Failed to determine iocage pool: empty output from 'iocage get --pool'")

            def _fetch_hooks(hostname):
                jail_hooks = []
                root_dir = f"/{iocage_pool}/iocage/jails/{hostname}/root"
                for hook in hooks_results:
                    hook_path = posixpath.join(root_dir, hook.lstrip("/"))
                    rc, hook_stdout = self._exec(ctx, ["cat", hook_path], check=False)
                    jail_hooks.append(hook_stdout.strip() if rc == 0 else "-")
                return hostname, jail_hooks

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                for hostname, jail_hooks in executor.map(_fetch_hooks, hostnames):
                    results["_meta"]["hostvars"][hostname]["iocage_hooks"] = jail_hooks

        if inventory_hostname_tag:
            renamed_hostvars = {}
            for hostname, host_vars in results["_meta"]["hostvars"].items():
                notes = host_vars.get("iocage_properties", {}).get("notes", "")
                tags = dict(tag.split("=", 1) for tag in notes.split() if "=" in tag)
                if inventory_hostname_tag in tags:
                    alias = tags[inventory_hostname_tag]
                elif inventory_hostname_required:
                    raise AnsibleError(
                        f"Mandatory tag {inventory_hostname_tag!r} is missing in the properties notes for jail {hostname!r}."
                    )
                else:
                    alias = hostname

                if alias in renamed_hostvars:
                    raise AnsibleError(
                        f"Duplicate inventory hostname {alias!r} produced by inventory_hostname_tag "
                        f"{inventory_hostname_tag!r} (collision on jail {hostname!r})."
                    )
                renamed_hostvars[alias] = host_vars
            results["_meta"]["hostvars"] = renamed_hostvars

        return results

    def get_jails(self, t_stdout, results):
        lines = t_stdout.splitlines()
        sep_idx = next((idx for idx, line in enumerate(lines) if _HEADER_SEP_RE.match(line)), None)
        if sep_idx is None or sep_idx == 0:
            return

        header_line = lines[sep_idx - 1]
        indices = [i for i, val in enumerate(header_line) if val == "|"]
        if len(indices) < 2:
            return

        spans = [(i + 1, j) for i, j in zip(indices[:-1], indices[1:])]
        headers = [header_line[start:end].strip().lower() for start, end in spans]
        current_cells = [[] for _header in headers]

        def _commit_row():
            if not any(cell.strip() for col in current_cells for cell in col):
                return
            values = [
                _join_wrapped_cells(col_lines, end - start)
                for col_lines, (start, end) in zip(current_cells, spans)
            ]
            row = dict(zip(headers, values))
            iocage_name = row.get("name", "")
            if not iocage_name:
                return

            iocage_ip4_dict = _parse_ip4(row.get("ip4", "-"))
            iocage_ip4 = (
                ",".join(d["ip"] for d in iocage_ip4_dict["ip4"])
                if iocage_ip4_dict["ip4"]
                else "-"
            )

            results["_meta"]["hostvars"][iocage_name] = {
                "iocage_name": iocage_name,
                "iocage_jid": row.get("jid", "-"),
                "iocage_boot": row.get("boot", "-"),
                "iocage_state": row.get("state", "-"),
                "iocage_type": row.get("type", "-"),
                "iocage_release": row.get("release", "-"),
                "iocage_ip4_dict": iocage_ip4_dict,
                "iocage_ip4": iocage_ip4,
                "iocage_ip6": row.get("ip6", "-"),
                "iocage_template": row.get("template", "-"),
                "iocage_basejail": row.get("basejail", "-"),
            }

        data_start = sep_idx + 1
        for line in lines[data_start:]:
            if line.startswith("+"):
                _commit_row()
                current_cells = [[] for _header in headers]
            elif line.startswith("|"):
                for col_idx, (start, end) in enumerate(spans):
                    current_cells[col_idx].append(line[start:end])

        _commit_row()

    def get_properties(self, t_stdout, results, hostname):
        properties = {}
        for line in t_stdout.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                properties[key] = val
        results["_meta"]["hostvars"][hostname]["iocage_properties"] = properties

    def populate(self, results):
        strict = self.get_option("strict")

        for hostname, host_vars in results["_meta"]["hostvars"].items():
            self.inventory.add_host(hostname, group="all")
            for var, value in host_vars.items():
                self.inventory.set_variable(hostname, var, value)
            self._set_composite_vars(self.get_option("compose"), host_vars, hostname, strict=strict)
            self._add_host_to_composed_groups(self.get_option("groups"), host_vars, hostname, strict=strict)
            self._add_host_to_keyed_groups(self.get_option("keyed_groups"), host_vars, hostname, strict=strict)
