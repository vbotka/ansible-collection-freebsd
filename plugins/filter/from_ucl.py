# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

DOCUMENTATION = r"""
name: from_ucl
short_description: Parse a UCL string into a Python data structure
version_added: "1.0.0"
author:
  - Vladimir Botka (@vbotka)
requirements:
  - ucl (Python bindings for libucl)
description:
  - Parses a Universal Configuration Language (UCL) string into a Python dictionary or data structure.
positional: _input
options:
  _input:
    description:
      - UCL string to parse.
    type: str
    required: true
"""

EXAMPLES = r"""
- name: Parse a UCL configuration object into a dictionary
  ansible.builtin.set_fact:
    result: "{{ pkg_repo_ucl | vbotka.freebsd.from_ucl }}"
  vars:
    pkg_repo_ucl: |
      FreeBSD {
          url = "pkg+http://pkg.FreeBSD.org/${ABI}/quarterly";
          mirror_type = "srv";
          signature_type = "fingerprints";
          fingerprints = "/usr/share/keys/pkg";
          enabled = true;
          priority = 100;
      }

# result =>
# {
#   "FreeBSD": {
#     "enabled": true,
#     "fingerprints": "/usr/share/keys/pkg",
#     "mirror_type": "srv",
#     "priority": 100,
#     "signature_type": "fingerprints",
#     "url": "pkg+http://pkg.FreeBSD.org/${ABI}/quarterly"
#   }
# }

- name: Parse a top-level UCL array of objects into a list of dictionaries
  ansible.builtin.set_fact:
    pkg_list: "{{ pkg_list_ucl | vbotka.freebsd.from_ucl }}"
  vars:
    pkg_list_ucl: |
      [
        {
          name = "git";
          enabled = true;
        },
        {
          name = "vim";
          enabled = false;
        }
      ]

# pkg_list =>
# [
#   {
#     "enabled": true,
#     "name": "git"
#   },
#   {
#     "enabled": false,
#     "name": "vim"
#   }
# ]
"""

RETURN = r"""
_value:
  description:
    - Parsed Python dictionary or data structure from UCL.
  type: raw
  returned: success
"""

from collections.abc import Callable
from typing import Any

try:
    import ucl
except ImportError as err:
    HAS_LIBUCL = False
    UCL_IMPORT_ERROR: ImportError | None = err
else:
    HAS_LIBUCL = True
    UCL_IMPORT_ERROR = None

from ansible.errors import AnsibleFilterError
from ansible.module_utils.basic import missing_required_lib
from ansible.module_utils.common.text.converters import to_text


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


def from_ucl(data: Any) -> Any:
    """Parse a UCL string into a Python data structure."""
    if not HAS_LIBUCL:
        raise AnsibleFilterError(
            f"{missing_required_lib('ucl')} ('from_ucl' runs on the Ansible controller).",
            orig_exc=UCL_IMPORT_ERROR,
        ) from UCL_IMPORT_ERROR

    if not isinstance(data, (str, bytes)):
        raise AnsibleFilterError(
            f"Invalid input type for 'from_ucl': expected str or bytes, got {type(data).__name__}."
        )

    try:
        text = to_text(data, errors="strict") if isinstance(data, bytes) else data
    except UnicodeDecodeError as err:
        raise AnsibleFilterError(
            f"Failed to decode UCL bytes as UTF-8: {err}",
            orig_exc=err,
        ) from err

    try:
        return _ucl_loads(text)
    except AnsibleFilterError:
        raise
    except Exception as err:
        raise AnsibleFilterError(
            f"Failed to parse UCL string: {err}",
            orig_exc=err,
        ) from err


class FilterModule:
    """Ansible filter plugin for parsing UCL data."""

    def filters(self) -> dict[str, Callable[..., Any]]:
        return {
            "from_ucl": from_ucl,
        }
