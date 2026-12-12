# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

DOCUMENTATION = r"""
name: to_ucl
short_description: Convert data to a UCL string
version_added: "1.0.0"
author:
  - Vladimir Botka (@vbotka)
requirements:
  - ucl (Python bindings for libucl)
  - msgpack (optional, required only when C(input_format=msgpack))
description:
  - Converts a Python/YAML data structure, or serialized JSON, YAML, UCL, or MessagePack input, into a Universal Configuration Language (UCL) formatted string.
positional: _input, input_format
options:
  _input:
    description:
      - Data structure or serialized input to convert to UCL.
    type: raw
    required: true
  input_format:
    description:
      - Format of the input data.
      - C(python) treats the input as a native Python/Ansible data structure (strings are kept as strings).
      - C(yaml) accepts either a serialized YAML string/bytes or an already-parsed YAML structure (such as a dictionary or list).
    type: str
    default: python
    choices:
      - python
      - json
      - yaml
      - ucl
      - msgpack
  bool_as_yesno:
    description:
      - Convert boolean values (and C("yes")/C("no") strings) to bare C(yes)/C(no) for FreeBSD-style config files.
    type: bool
    default: false
"""

EXAMPLES = r"""
- name: Convert a Python/Ansible dictionary to UCL with yes/no booleans
  ansible.builtin.set_fact:
    result_python: "{{ pkg_repo_config | vbotka.freebsd.to_ucl(bool_as_yesno=true) }}"
  vars:
    pkg_repo_config:
      FreeBSD:
        url: "pkg+http://pkg.FreeBSD.org/${ABI}/quarterly"
        mirror_type: "srv"
        signature_type: "fingerprints"
        fingerprints: "/usr/share/keys/pkg"
        enabled: true
        priority: 100

# result_python =>
# FreeBSD {
#     url = "pkg+http://pkg.FreeBSD.org/${ABI}/quarterly";
#     mirror_type = "srv";
#     signature_type = "fingerprints";
#     fingerprints = "/usr/share/keys/pkg";
#     enabled = yes;
#     priority = 100;
# }

- name: Convert a JSON string to UCL
  ansible.builtin.set_fact:
    result_json: "{{ simple_json | vbotka.freebsd.to_ucl('json') }}"
  vars:
    simple_json: '{"enabled": true, "count": 1}'

# result_json =>
# enabled = true;
# count = 1;

- name: Convert a YAML dictionary to UCL
  ansible.builtin.set_fact:
    result_yaml: "{{ simple_yaml | vbotka.freebsd.to_ucl('yaml') }}"
  vars:
    simple_yaml:
      enabled: true
      count: 1

# result_yaml =>
# enabled = true;
# count = 1;

- name: Convert a YAML string to UCL
  ansible.builtin.set_fact:
    result_yaml_str: "{{ simple_yaml_str | vbotka.freebsd.to_ucl('yaml') }}"
  vars:
    simple_yaml_str: |
      enabled: true
      count: 1

# result_yaml_str =>
# enabled = true;
# count = 1;

- name: Normalize a UCL string and convert booleans to yes/no
  ansible.builtin.set_fact:
    result_ucl: "{{ simple_ucl | vbotka.freebsd.to_ucl('ucl', bool_as_yesno=true) }}"
  vars:
    simple_ucl: |
      enabled = true;
      count = 1;

# result_ucl =>
# enabled = yes;
# count = 1;

- name: Convert MessagePack bytes to UCL
  ansible.builtin.set_fact:
    result_msgpack: "{{ simple_msgpack | vbotka.freebsd.to_ucl('msgpack') }}"
  vars:
    simple_msgpack: !!binary gqdlbmFibGVkw6Vjb3VudAE=

# result_msgpack =>
# enabled = true;
# count = 1;
"""

RETURN = r"""
_value:
  description:
    - UCL formatted string.
  type: str
  returned: success
"""

from collections import UserString
from collections.abc import Callable, Mapping, Sequence, Set
import json
import re
from typing import Any

try:
    import ucl
except ImportError as err:
    HAS_LIBUCL = False
    UCL_IMPORT_ERROR: ImportError | None = err
else:
    HAS_LIBUCL = True
    UCL_IMPORT_ERROR = None

try:
    import msgpack
except ImportError as err:
    HAS_MSGPACK = False
    MSGPACK_IMPORT_ERROR: ImportError | None = err
else:
    HAS_MSGPACK = True
    MSGPACK_IMPORT_ERROR = None

import yaml

from ansible.errors import AnsibleFilterError
from ansible.module_utils.basic import missing_required_lib
from ansible.module_utils.common.text.converters import to_text
from ansible.module_utils.parsing.convert_bool import boolean

SUPPORTED_INPUT_FORMATS = ("python", "json", "yaml", "ucl", "msgpack")

_BOOL_YES_RE = re.compile(
    r'^(\s*(?:"(?:[^"\\]|\\.)*"|[^\s"=][^=\n]*?)\s*=\s*)(?:true|"yes")\s*;(?=\s*$)',
    re.MULTILINE,
)
_BOOL_NO_RE = re.compile(
    r'^(\s*(?:"(?:[^"\\]|\\.)*"|[^\s"=][^=\n]*?)\s*=\s*)(?:false|"no")\s*;(?=\s*$)',
    re.MULTILINE,
)


def _to_key(key: Any) -> str:
    """Convert a mapping key into a native Python str."""
    if isinstance(key, (bytes, bytearray)):
        return to_text(bytes(key), errors="strict")
    return str(key)


def _to_primitive(val: Any) -> Any:
    """Recursively convert Ansible/custom objects into native Python primitives."""
    if val is None:
        return None
    if isinstance(val, bool):
        return bool(val)
    if isinstance(val, int):
        return int(val)
    if isinstance(val, float):
        return float(val)
    if isinstance(val, (str, UserString)) or getattr(val, "__ENCRYPTED__", False):
        return str(val)
    if isinstance(val, (bytes, bytearray)):
        return to_text(bytes(val), errors="strict")
    if isinstance(val, Mapping):
        return {_to_key(k): _to_primitive(v) for k, v in val.items()}
    if isinstance(val, (Set, Sequence)):
        return [_to_primitive(item) for item in val]
    return str(val)


def _as_text(data: Any, input_format: str) -> str:
    """Validate serialized text input and decode bytes as UTF-8."""
    if not isinstance(data, (str, bytes, bytearray)):
        raise AnsibleFilterError(
            f"Invalid input type for input_format='{input_format}': "
            f"expected str or bytes, got {type(data).__name__}. "
            "Use input_format='python' for native data structures."
        )
    if isinstance(data, (bytes, bytearray)):
        try:
            return to_text(bytes(data), errors="strict")
        except UnicodeDecodeError as err:
            raise AnsibleFilterError(
                f"Failed to decode {input_format} input bytes as UTF-8: {err}",
                orig_exc=err,
            ) from err
    return data


def _ucl_loads(text: str) -> Any:
    """Parse UCL text using ucl.loads or ucl.load depending on the installed binding."""
    loads_fn = getattr(ucl, "loads", None)
    if callable(loads_fn):
        return loads_fn(text)
    load_fn = getattr(ucl, "load", None)
    if callable(load_fn):
        return load_fn(text)
    raise AnsibleFilterError(
        "The installed 'ucl' module does not provide a callable 'loads' or 'load' function."
    )


def _ucl_dump(data: Any, emitter_flag: int) -> str:
    """Serialize data to UCL text using ucl.dump or ucl.dumps."""
    dump_fn = getattr(ucl, "dump", None)
    if callable(dump_fn):
        out = dump_fn(data, emitter_flag)
    else:
        dumps_fn = getattr(ucl, "dumps", None)
        if not callable(dumps_fn):
            raise AnsibleFilterError(
                "The installed 'ucl' module does not provide a callable 'dump' or 'dumps' function."
            )
        out = dumps_fn(data, emitter_flag)

    if isinstance(out, (bytes, bytearray)):
        return to_text(bytes(out), errors="strict")
    return str(out)


def _parse_input(data: Any, input_format: str) -> Any:
    """Parse input data according to input_format."""
    if input_format == "python":
        return data

    if input_format == "json":
        text = _as_text(data, input_format)
        return json.loads(text)

    if input_format == "yaml":
        if isinstance(data, (str, bytes, bytearray)):
            text = _as_text(data, input_format)
            return yaml.safe_load(text)
        return data

    if input_format == "ucl":
        text = _as_text(data, input_format)
        return _ucl_loads(text)

    if input_format == "msgpack":
        if not HAS_MSGPACK:
            raise AnsibleFilterError(
                f"{missing_required_lib('msgpack')} (required when input_format='msgpack').",
                orig_exc=MSGPACK_IMPORT_ERROR,
            ) from MSGPACK_IMPORT_ERROR
        if not isinstance(data, (bytes, bytearray)):
            raise AnsibleFilterError(
                f"Invalid input type for input_format='msgpack': "
                f"expected bytes or bytearray, got {type(data).__name__}."
            )
        return msgpack.unpackb(bytes(data), raw=False)

    raise AnsibleFilterError(
        f"Invalid input_format '{input_format}'. Supported options: {', '.join(SUPPORTED_INPUT_FORMATS)}."
    )


def to_ucl(data: Any, input_format: str = "python", bool_as_yesno: bool = False) -> str:
    """Convert supported input data into a UCL formatted string."""
    if not HAS_LIBUCL:
        raise AnsibleFilterError(
            f"{missing_required_lib('ucl')} ('to_ucl' runs on the Ansible controller).",
            orig_exc=UCL_IMPORT_ERROR,
        ) from UCL_IMPORT_ERROR

    if not isinstance(input_format, str) or input_format not in SUPPORTED_INPUT_FORMATS:
        raise AnsibleFilterError(
            f"Invalid input_format '{input_format}'. Supported options: {', '.join(SUPPORTED_INPUT_FORMATS)}."
        )

    try:
        use_yesno = boolean(bool_as_yesno, strict=True)
    except (TypeError, ValueError) as err:
        raise AnsibleFilterError(
            f"Invalid value for 'bool_as_yesno': {err}",
            orig_exc=err,
        ) from err

    try:
        parsed_data = _parse_input(data, input_format)
        clean_data = _to_primitive(parsed_data)
        config_emitter = getattr(ucl, "UCL_EMIT_CONFIG", 2)
        out = _ucl_dump(clean_data, config_emitter)
    except AnsibleFilterError:
        raise
    except Exception as err:
        raise AnsibleFilterError(
            f"Failed to convert {input_format} input to UCL: {err}",
            orig_exc=err,
        ) from err

    if use_yesno:
        out = _BOOL_YES_RE.sub(r"\1yes;", out)
        out = _BOOL_NO_RE.sub(r"\1no;", out)

    return out


class FilterModule:
    """Ansible filter plugin for serializing data to UCL."""

    def filters(self) -> dict[str, Callable[..., Any]]:
        return {
            "to_ucl": to_ucl,
        }
