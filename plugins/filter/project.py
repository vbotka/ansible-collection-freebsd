# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from collections.abc import Set as AbstractSet
from typing import Any

from ansible.errors import AnsibleFilterError

DOCUMENTATION = r"""
  name: project
  short_description: Restructure project into host-mapped and class-mapped dictionaries
  version_added: "1.0.4"
  author:
    - Vladimir Botka (@vbotka)
  description:
    - Restructures a dictionary of services (jails) and their hosts defined with C(vmm) and
      C(class) attributes.
    - Groups full service specifications under their respective target hypervisor (C(vmm)).
    - Inverts the C(class) attribute into a reverse-lookup dictionary mapping class names to lists
      of service names.
  options:
    _input:
      description:
        - A dictionary of services, keyed by service name.
        - Each service dictionary may contain an optional string attribute C(vmm) and an optional
          C(class) attribute (either a list of strings or a single string).
        - Services with an omitted, C(null), or empty C(vmm) are omitted from the C(vmm) mapping.
      type: dict
      required: true
"""

EXAMPLES = r"""
- name: Transform project dictionary
  vars:
    project:
      logserv-1:
        class: [logserv]
        vmm: iocage_01
      http-1:
        class: [http, logclient]
        vmm: iocage_02
      db-1:
        class: [db, logclient]
        vmm: iocage_02
      http-2:
        class: [http, logclient]
        vmm: iocage_04
      db-2:
        class: [db, logclient]
        vmm: iocage_04
  ansible.builtin.set_fact:
    restructured: "{{ project | vbotka.freebsd.project }}"

# Access services running on iocage_02:
# {{ restructured.vmm.iocage_02 }}

# Access all services in class 'logclient':
# {{ restructured.class.logclient }}
"""

RETURN = r"""
  _value:
    description: A dictionary containing two top-level keys C(vmm) and C(class).
    type: dict
    returned: always
    contains:
      vmm:
        description:
          - A dictionary where each key is a VMM host name.
          - Each value is a dictionary of the services allocated to that VMM, preserving original
            service attributes.
        type: dict
        sample:
          iocage_01:
            logserv-1:
              class: [logserv]
              vmm: iocage_01
          iocage_02:
            http-1:
              class: [http, logclient]
              vmm: iocage_02
            db-1:
              class: [db, logclient]
              vmm: iocage_02
          iocage_04:
            http-2:
              class: [http, logclient]
              vmm: iocage_04
            db-2:
              class: [db, logclient]
              vmm: iocage_04
      class:
        description:
          - A dictionary where each key is a class category name.
          - Each value is a list of unique service names associated with that class.
        type: dict
        sample:
          logserv:
            - logserv-1
          http:
            - http-1
            - http-2
          logclient:
            - http-1
            - db-1
            - http-2
            - db-2
          db:
            - db-1
            - db-2
"""


def project(data: Mapping[str, Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """Restructure a project mapping into 'vmm' and 'class' lookup dictionaries."""
    if not isinstance(data, Mapping):
        raise AnsibleFilterError(
            f"The 'project' filter expects a dictionary as input, got {type(data).__name__}"
        )

    vmm: dict[str, dict[str, dict[str, Any]]] = {}
    classes: dict[str, list[str]] = {}

    for name, item in data.items():
        if not isinstance(item, Mapping):
            raise AnsibleFilterError(
                f"Service definition for '{name}' must be a dictionary, got {type(item).__name__}"
            )

        # Build vmm mapping
        vmm_host = item.get("vmm")
        if vmm_host is not None:
            if not isinstance(vmm_host, str):
                raise AnsibleFilterError(
                    f"Attribute 'vmm' in '{name}' must be a string, "
                    f"got {type(vmm_host).__name__}"
                )
            if vmm_host:
                vmm.setdefault(vmm_host, {})[name] = dict(item)

        # Build class mapping (accept None, string, or sequence/set of strings)
        item_classes = item.get("class")
        normalized_classes: Iterable[Any]
        if item_classes is None:
            normalized_classes = ()
        elif isinstance(item_classes, str):
            normalized_classes = (item_classes,) if item_classes else ()
        elif isinstance(item_classes, (bytes, bytearray)) or not isinstance(
            item_classes, (Sequence, AbstractSet)
        ):
            raise AnsibleFilterError(
                f"Attribute 'class' in '{name}' must be a list or string, "
                f"got {type(item_classes).__name__}"
            )
        else:
            normalized_classes = item_classes

        seen_classes: set[str] = set()
        for cls in normalized_classes:
            if not isinstance(cls, str) or not cls:
                got = repr(cls) if isinstance(cls, str) else type(cls).__name__
                raise AnsibleFilterError(
                    f"Attribute 'class' in '{name}' must contain non-empty strings, got {got}"
                )
            if cls not in seen_classes:
                seen_classes.add(cls)
                classes.setdefault(cls, []).append(name)

    return {
        "vmm": vmm,
        "class": classes,
    }


class FilterModule:
    """Ansible filter plugin entry point."""

    def filters(self) -> dict[str, Callable[..., Any]]:
        return {"project": project}
