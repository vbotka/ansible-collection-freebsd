# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

DOCUMENTATION = r"""
name: clean_unsafe
short_description: Recursively remove __ansible_unsafe wrappers
version_added: "1.1.0"
author:
  - Vladimir Botka (@vbotka)
description:
  - Recursively traverses nested data structures (mappings, sequences, and sets)
    and removes C(__ansible_unsafe) wrapper dictionaries, legacy Ansible unsafe
    objects (C(AnsibleUnsafeText), C(AnsibleUnsafeBytes), C(NativeJinjaUnsafeText)),
    and Ansible tagged or lazy wrapper objects.
  - Converts unwrapped keys and values to their clean native Python types
    (C(dict), C(list), C(tuple), C(set), C(frozenset), C(str), C(bytes), C(int),
    C(float)), allowing serialization to YAML or JSON without emitting
    C(__ansible_unsafe) keys.
positional: _input
options:
  _input:
    description: Data structure or scalar containing C(__ansible_unsafe) or Ansible unsafe/tagged objects.
    type: raw
    required: true
notes:
  - Removing unsafe wrappers strips Ansible's protection against unintended Jinja2
    template evaluation in older Ansible versions. Use this filter only for
    serialization, display, or on trusted data.
"""

EXAMPLES = r"""
# Raw structure with __ansible_unsafe wrappers:
# jail_vars:
#   log-server-01:
#     iocage_basejail:
#       __ansible_unsafe: 'no'
#     iocage_ip4:
#       __ansible_unsafe: 172.16.99.10
#     iocage_hooks:
#       - __ansible_unsafe: '-'

- name: Clean unsafe wrapper objects from inventory hostvars
  ansible.builtin.set_fact:
    clean_hostvars: "{{ jail_vars | vbotka.freebsd.clean_unsafe }}"

# clean_hostvars is now:
#   log-server-01:
#     iocage_basejail: 'no'
#     iocage_ip4: '172.16.99.10'
#     iocage_hooks:
#       - '-'

- name: Display cleaned dictionary as YAML without __ansible_unsafe artifacts
  ansible.builtin.debug:
    msg: "{{ jail_vars | vbotka.freebsd.clean_unsafe | ansible.builtin.to_nice_yaml }}"
"""

RETURN = r"""
_value:
  description: The cleaned data structure with all C(__ansible_unsafe) wrappers stripped.
  type: raw
"""

from collections.abc import Callable, Mapping, Sequence, Set as AbstractSet
from typing import Any

from ansible.errors import AnsibleFilterError
from jinja2.runtime import Undefined

try:
    from ansible.utils.unsafe_proxy import AnsibleUnsafe as _AnsibleUnsafe
except ImportError:
    _ANSIBLE_UNSAFE_TYPES: tuple[type[Any], ...] = ()
else:
    _ANSIBLE_UNSAFE_TYPES = (_AnsibleUnsafe,)


def _is_ansible_wrapped(data: Any) -> bool:
    """Return True if data is an Ansible unsafe, YAML, or tagged wrapper type."""
    if isinstance(data, _ANSIBLE_UNSAFE_TYPES):
        return True
    return type(data).__module__.startswith("ansible.")


def _clean_unsafe(data: Any, active: set[int]) -> Any:
    if data is None or type(data) in (bool, int, float, str, bytes):
        return data

    if isinstance(data, Undefined) or getattr(data, "__ENCRYPTED__", False):
        return data

    obj_id = id(data)
    if obj_id in active:
        raise AnsibleFilterError("Circular reference detected while cleaning unsafe data.")

    if isinstance(data, Mapping):
        active.add(obj_id)
        try:
            if len(data) == 1 and "__ansible_unsafe" in data:
                return _clean_unsafe(data["__ansible_unsafe"], active)
            return {
                _clean_unsafe(k, active): _clean_unsafe(v, active)
                for k, v in data.items()
            }
        finally:
            active.remove(obj_id)

    if isinstance(data, AbstractSet):
        active.add(obj_id)
        try:
            if isinstance(data, frozenset):
                return frozenset(_clean_unsafe(item, active) for item in data)
            return {_clean_unsafe(item, active) for item in data}
        finally:
            active.remove(obj_id)

    if isinstance(data, Sequence) and not isinstance(data, (str, bytes, bytearray, memoryview)):
        active.add(obj_id)
        try:
            if isinstance(data, tuple):
                return tuple(_clean_unsafe(item, active) for item in data)
            return [_clean_unsafe(item, active) for item in data]
        finally:
            active.remove(obj_id)

    if _is_ansible_wrapped(data):
        if isinstance(data, bytes):
            return bytes(data)
        if isinstance(data, str):
            return str(data)
        if isinstance(data, int):  # bool is already returned in the fast path above
            return int(data)
        if isinstance(data, float):
            return float(data)

    return data


def clean_unsafe(data: Any) -> Any:
    """Recursively strip `__ansible_unsafe` wrappers and Ansible unsafe/tagged objects."""
    return _clean_unsafe(data, set())


class FilterModule:
    """Ansible Jinja2 filter to clean __ansible_unsafe objects."""

    def filters(self) -> dict[str, Callable[[Any], Any]]:
        return {
            "clean_unsafe": clean_unsafe,
        }
