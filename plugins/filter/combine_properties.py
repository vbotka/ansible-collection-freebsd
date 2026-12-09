# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
  name: combine_properties
  collection: vbotka.freebsd
  short_description: Combine jail manager properties and notes into key=value string
  version_added: "1.1.0"
  author:
    - Vladimir Botka (@vbotka)
  description:
    - Merges default/global properties with specification-specific jail manager properties.
    - Concatenates notes from multiple levels preserving a specific precedence order.
    - Supports configurable metadata attributes appended to notes (such as C(vmm), C(class), C(swarm)).
    - Accepts C(spec) directly as a mapping, a string identifier, or a C(dict2items) element (with C(key) and C(value)).
    - Removes existing C(notes) keys from property dicts and appends a single C(notes="...") attribute.
    - Formats all output key=value pairs into a single space-delimited string.
  positional: _input, host, spec
  options:
    _input:
      description:
        - Base/global properties dictionary.
      type: dictionary
      required: true
    host:
      description:
        - Target inventory hostname (e.g. C(inventory_hostname)) used for the C(vmm=...) note attribute.
      type: string
      required: true
    spec:
      description:
        - The specification dictionary (defining a jail or a swarm) or an item from C(dict2items).
        - May also be passed as a plain string identifier.
      type: raw
      required: true
    notes:
      description:
        - List of metadata keys to append to the notes string in order.
        - Supports standard dynamic keys like C(vmm), C(class), and specification attributes like C(swarm).
      type: list
      elements: string
      default: ['vmm', 'class']
      required: false
"""

EXAMPLES = r"""
# Using jails or swarms with dict2items (default notes: vmm, class):
- name: Combine jail/swarm properties in a dict2items loop
  ansible.builtin.debug:
    msg: "{{ properties | d({}) | vbotka.freebsd.combine_properties(inventory_hostname, item) }}"
  loop: "{{ jails | dict2items }}"

# Appending custom notes attributes (swarm):
- name: Combine properties and append swarm to notes
  ansible.builtin.debug:
    msg: "{{ properties | d({}) | vbotka.freebsd.combine_properties(inventory_hostname, item, notes=['vmm', 'class', 'swarm']) }}"
  loop: "{{ swarms | dict2items }}"
"""

RETURN = r"""
  _value:
    description: Single-line string containing combined key=value pairs and notes.
    type: string
    sample: 'bpf=1 dhcp=1 vnet=1 boot=1 notes="alias=www_02 vmm=iocage_06 class=nginx swarm=swarm_01"'
    returned: always
"""

from collections.abc import Mapping, Sequence

from ansible.errors import AnsibleFilterTypeError


def _extract_spec(spec):
    """Extract (spec_name, data) from a mapping, dict2items item, string, or None."""
    if spec is None:
        return "", {}

    if isinstance(spec, Mapping):
        if set(spec.keys()) == {"key", "value"} and (
            spec["value"] is None or isinstance(spec["value"], Mapping)
        ):
            raw_key = spec.get("key")
            spec_name = "" if raw_key is None else str(raw_key)
            data = dict(spec["value"]) if isinstance(spec["value"], Mapping) else {}
            return spec_name, data

        data = dict(spec)
        raw_name = data.get("key")
        if raw_name is None:
            raw_name = data.get("name")
        spec_name = "" if raw_name is None else str(raw_name)
        return spec_name, data

    if isinstance(spec, str):
        return spec, {}

    if isinstance(spec, int) and not isinstance(spec, bool):
        return str(spec), {}

    raise AnsibleFilterTypeError(
        f"spec must be a mapping, string, or None, got {type(spec).__name__}"
    )


def _normalize_notes_keys(notes):
    """Normalize and deduplicate requested metadata note keys while preserving order."""
    if notes is None:
        raw_keys = ["vmm", "class"]
    elif isinstance(notes, Sequence) and not isinstance(notes, (str, bytes)):
        raw_keys = list(notes)
    elif isinstance(notes, str):
        raw_keys = [notes]
    else:
        raise AnsibleFilterTypeError(
            f"notes must be a list or string, got {type(notes).__name__}"
        )

    seen = set()
    result = []
    for item in raw_keys:
        if item is None:
            continue
        if not isinstance(item, str):
            raise AnsibleFilterTypeError(
                f"notes elements must be strings, got {type(item).__name__}"
            )
        key = item.strip()
        if key and key not in seen:
            seen.add(key)
            result.append(key)
    return result


def _normalize_note_source(value):
    """Convert a note entry (string or sequence of strings) into a clean string."""
    if value is None:
        return ""
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        parts = [str(v).strip() for v in value if v is not None and str(v).strip()]
        return " ".join(parts)
    return str(value).strip()


def _format_note_value(value):
    """Format scalar or sequence values into a comma-separated note value string."""
    if value is None:
        return ""
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        parts = [str(v).strip() for v in value if v is not None and str(v).strip()]
        return ",".join(parts)
    return str(value).strip()


def _resolve_note_key(key, host, spec_name, data):
    """Resolve value for dynamic and arbitrary note keys."""
    if key == "vmm":
        return f"vmm={host}" if host else ""

    if key == "class":
        class_str = _format_note_value(data.get("class"))
        return f"class={class_str}" if class_str else ""

    if key == "swarm":
        swarm_raw = data.get("swarm")
        swarm_val = (
            spec_name
            if swarm_raw is None or swarm_raw == ""
            else _format_note_value(swarm_raw)
        )
        return f"swarm={swarm_val}" if swarm_val else ""

    if key in data:
        val_str = _format_note_value(data[key])
        return f"{key}={val_str}" if val_str else ""

    return ""


def _format_property_token(key, value):
    """Format a key=value property token, quoting values containing spaces or quotes."""
    val_str = str(value)
    if any(ch.isspace() for ch in val_str) or '"' in val_str:
        if len(val_str) >= 2 and val_str.startswith('"') and val_str.endswith('"'):
            return f"{key}={val_str}"
        escaped = val_str.replace('"', '\\"')
        return f'{key}="{escaped}"'
    return f"{key}={val_str}"


def combine_properties(properties, host, spec, notes=None):
    """
    Combine global/host properties with spec-specific properties and notes,
    extracting data directly from spec (jail or swarm specification).
    """
    if properties is None:
        base_props = {}
    elif isinstance(properties, Mapping):
        base_props = dict(properties)
    else:
        raise AnsibleFilterTypeError(
            f"properties must be a mapping or None, got {type(properties).__name__}"
        )

    if host is None:
        host_str = ""
    elif isinstance(host, str):
        host_str = host.strip()
    else:
        raise AnsibleFilterTypeError(
            f"host must be a string, got {type(host).__name__}"
        )

    spec_name, data = _extract_spec(spec)

    raw_spec_props = data.get("properties")
    if raw_spec_props is None:
        spec_props = {}
    elif isinstance(raw_spec_props, Mapping):
        spec_props = dict(raw_spec_props)
    else:
        raise AnsibleFilterTypeError(
            f"spec.properties must be a mapping or None, got {type(raw_spec_props).__name__}"
        )

    notes_keys = _normalize_notes_keys(notes)

    # 1. Base user notes in precedence order
    notes_source = [
        _normalize_note_source(data.get("notes")),
        _normalize_note_source(spec_props.get("notes")),
        _normalize_note_source(base_props.get("notes")),
    ]

    # 2. Append optional metadata note keys in specified order
    for key in notes_keys:
        val = _resolve_note_key(key, host_str, spec_name, data)
        if val:
            notes_source.append(val)

    notes_combined = " ".join(n for n in notes_source if n).replace('"', '\\"')

    # 3. Combine properties (spec properties override global properties)
    combined = dict(base_props)
    combined.update(spec_props)
    combined.pop("notes", None)

    # 4. Format output
    tokens = [
        _format_property_token(k, v)
        for k, v in combined.items()
        if k is not None and str(k) != "" and v is not None
    ]
    tokens.append(f'notes="{notes_combined}"')

    return " ".join(tokens)


class FilterModule(object):
    """Ansible jinja2 filter plugin definitions."""

    def filters(self):
        return {
            "combine_properties": combine_properties,
        }
