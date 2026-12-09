# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from collections.abc import Mapping
import ipaddress
import re
from typing import Any

from ansible.errors import AnsibleFilterError

DOCUMENTATION = r"""
name: iocage
short_description: Parses iocage lists
version_added: "1.0.0"
author:
  - Vladimir Botka (@vbotka)
description:
  - Parses FreeBSD C(iocage list) command outputs into structured dictionaries or lists.
  - Supports both default ASCII table outputs and C(-h)/C(--header) scripting outputs.
positional: _input, dataset
options:
  _input:
    description:
      - Either a dictionary of C(iocage) list outputs or a string of a single C(iocage) list output.
      - If option O(dataset) is V(None), the type of the input must be a dictionary.
      - Otherwise, the type of the input must be a string.
    type: raw
    required: true
  dataset:
    description:
      - Type of the C(iocage) dataset to parse.
      - If omitted or V(None), O(_input) must be a dictionary mapping dataset names to command outputs.
    type: str
    choices:
      - jails
      - plugins
      - releases
      - templates
"""

EXAMPLES = r"""
---
# Example 1: Parse all dataset outputs passed as a dictionary (e.g. ansible_local.iocage)
- name: Parse all iocage datasets
  ansible.builtin.debug:
    var: iocage_data
  vars:
    ansible_local:
      iocage:
        jails: |
          +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
          | JID |    NAME     | BOOT | STATE | TYPE |     RELEASE     |          IP4          | IP6 |   TEMPLATE    | BASEJAIL |
          +=====+=============+======+=======+======+=================+=======================+=====+===============+==========+
          | 1   | repos       | on   | up    | jail | 15.1-RELEASE-p1 | vnet0|172.16.99.21/24 | -   | ansible-repos | no       |
          +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
          | 2   | repos-devel | on   | up    | jail | 15.1-RELEASE-p1 | vnet0|172.16.99.22/24 | -   | ansible-repos | no       |
          +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
        plugins: |
          +-----+------+------+-------+------+---------+-----+-----+----------+--------+---------+
          | JID | NAME | BOOT | STATE | TYPE | RELEASE | IP4 | IP6 | TEMPLATE | PORTAL | DOC_URL |
          +=====+======+======+=======+======+=========+=====+=====+==========+========+=========+
          +-----+------+------+-------+------+---------+-----+-----+----------+--------+---------+
        releases: |
          +---------------+
          | Bases fetched |
          +===============+
          | 15.0-RELEASE  |
          +---------------+
          | 15.1-RELEASE  |
          +---------------+
        templates: |
          +------+-------------------------+------+-------+----------+-----------------+-----------------------+-----+----------+----------+
          | JID  |          NAME           | BOOT | STATE |   TYPE   |     RELEASE     |          IP4          | IP6 | TEMPLATE | BASEJAIL |
          +======+=========================+======+=======+==========+=================+=======================+=====+==========+==========+
          | None | ansible-apache          | off  | down  | template | 15.1-RELEASE-p1 | DHCP (not running)    | -   | -        | no       |
          +------+-------------------------+------+-------+----------+-----------------+-----------------------+-----+----------+----------+
          | None | ansible-client          | off  | down  | template | 15.1-RELEASE-p1 | DHCP (not running)    | -   | -        | no       |
          +------+-------------------------+------+-------+----------+-----------------+-----------------------+-----+----------+----------+
          | None | ansible-init            | off  | down  | template | 15.1-RELEASE-p1 | DHCP (not running)    | -   | -        | no       |
          +------+-------------------------+------+-------+----------+-----------------+-----------------------+-----+----------+----------+
    iocage_data: "{{ ansible_local.iocage | vbotka.freebsd.iocage }}"

# Resulting structure for iocage_data:
#   jails:
#     repos:
#       basejail: 'no'
#       boot: 'on'
#       ip4: '172.16.99.21'
#       ip4_dict:
#         ip4:
#           - ifc: 'vnet0'
#             ip: '172.16.99.21'
#             mask: '24'
#         msg: ''
#       ip6: '-'
#       jid: '1'
#       name: 'repos'
#       release: '15.1-RELEASE-p1'
#       state: 'up'
#       template: 'ansible-repos'
#       type: 'jail'
#     repos-devel:
#       basejail: 'no'
#       boot: 'on'
#       ip4: '172.16.99.22'
#       ip4_dict:
#         ip4:
#           - ifc: 'vnet0'
#             ip: '172.16.99.22'
#             mask: '24'
#         msg: ''
#       ip6: '-'
#       jid: '2'
#       name: 'repos-devel'
#       release: '15.1-RELEASE-p1'
#       state: 'up'
#       template: 'ansible-repos'
#       type: 'jail'
#   plugins: {}
#   releases:
#     - '15.0-RELEASE'
#     - '15.1-RELEASE'
#   templates:
#     ansible-apache:
#       basejail: 'no'
#       boot: 'off'
#       ip4: '-'
#       ip4_dict:
#         ip4: []
#         msg: 'DHCP (not running)'
#       ip6: '-'
#       jid: 'None'
#       name: 'ansible-apache'
#       release: '15.1-RELEASE-p1'
#       state: 'down'
#       template: '-'
#       type: 'template'
#     ansible-client: ...
#     ansible-init: ...

# Example 2: Parse single dataset outputs directly (including -rh headerless releases)
- name: Parse single iocage dataset outputs
  ansible.builtin.debug:
    msg:
      jails: "{{ iocage_jails | vbotka.freebsd.iocage('jails') }}"
      releases: "{{ iocage_releases | vbotka.freebsd.iocage('releases') }}"
  vars:
    iocage_jails: |
      +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
      | JID |    NAME     | BOOT | STATE | TYPE |     RELEASE     |          IP4          | IP6 |   TEMPLATE    | BASEJAIL |
      +=====+=============+======+=======+======+=================+=======================+=====+===============+==========+
      | 1   | repos       | on   | up    | jail | 15.1-RELEASE-p1 | vnet0|172.16.99.21/24 | -   | ansible-repos | no       |
      +-----+-------------+------+-------+------+-----------------+-----------------------+-----+---------------+----------+
    iocage_releases: |
      15.0-RELEASE
      15.1-RELEASE
"""

RETURN = r"""
_value:
  description:
    - A dictionary of all parsed datasets if option O(dataset) is V(None).
    - A dictionary of dataset entries keyed by name if option O(dataset) is V(jails), V(plugins), or V(templates).
      Each entry includes parsed C(ip4) (comma-separated IP addresses or V(-)) and C(ip4_dict)
      containing C(ip4) (list of C(ifc), C(ip), C(mask) dictionaries) and C(msg) (unparsed status text).
    - A list of release names if option O(dataset) is V(releases).
  type: raw
  returned: always
"""

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[mK]")
_IP4_PATTERN = re.compile(
    r"^([\w.-]+)\|((?:\d{1,3}\.){3}\d{1,3})(?:/(\d{1,2}))?$"
)
_TAB_HEADERS: dict[int, tuple[str, ...]] = {
    5: ("jid", "name", "state", "release", "ip4"),
    9: ("jid", "name", "boot", "state", "type", "release", "ip4", "ip6", "template"),
    10: (
        "jid",
        "name",
        "boot",
        "state",
        "type",
        "release",
        "ip4",
        "ip6",
        "template",
        "basejail",
    ),
    11: (
        "jid",
        "name",
        "boot",
        "state",
        "type",
        "release",
        "ip4",
        "ip6",
        "template",
        "portal",
        "doc_url",
    ),
}


def _strip_ansi(text: str) -> str:
    """Remove ANSI escape sequences if present."""
    if "\x1b" in text:
        return _ANSI_ESCAPE_RE.sub("", text)
    return text


def _parse_ip4(ip4_raw: str) -> dict[str, Any]:
    """Parse IPv4 configuration strings in the format interface|IP[/mask]."""
    iocage_ip4_dict: dict[str, Any] = {"ip4": [], "msg": ""}

    ip4_clean = ip4_raw.strip()
    if not ip4_clean or ip4_clean == "-":
        return iocage_ip4_dict

    items = [item.strip() for item in ip4_clean.split(",") if item.strip()]
    msgs: list[str] = []

    for item in items:
        match = _IP4_PATTERN.match(item)
        if match:
            ifc, ip, mask = match.groups()
            try:
                ipaddress.IPv4Address(ip)
            except ValueError:
                msgs.append(item)
                continue

            if mask is not None and not (0 <= int(mask) <= 32):
                msgs.append(item)
                continue

            iocage_ip4_dict["ip4"].append({
                "ifc": ifc,
                "ip": ip,
                "mask": mask if mask is not None else "-",
            })
        else:
            msgs.append(item)

    if msgs:
        iocage_ip4_dict["msg"] = " ".join(msgs)

    return iocage_ip4_dict


def _find_ascii_header_idx(lines: list[str]) -> int:
    """Find the header row index in an ASCII table."""
    for sep_char in ("=", "-"):
        for idx in range(len(lines) - 1):
            line = lines[idx]
            next_line = lines[idx + 1]
            if (
                line.startswith("|")
                and line.endswith("|")
                and next_line.startswith("+")
                and sep_char in next_line
            ):
                return idx
    return -1


def _parse_ascii_table(data: str) -> list[dict[str, str]]:
    """Generic ASCII table parser for iocage tabular outputs."""
    lines = [line.strip() for line in data.splitlines() if line.strip()]
    if len(lines) < 3:
        return []

    header_idx = _find_ascii_header_idx(lines)
    if header_idx == -1 or header_idx + 2 >= len(lines):
        return []

    header_line = lines[header_idx]
    col_indices = [i for i, char in enumerate(header_line) if char == "|"]
    if len(col_indices) < 2:
        return []

    headers = [
        header_line[i + 1:j].strip().lower().replace(" ", "_")
        for i, j in zip(col_indices[:-1], col_indices[1:])
    ]

    records: list[dict[str, str]] = []
    in_new_block = True

    for line in lines[header_idx + 2:]:
        if line.startswith("+"):
            in_new_block = True
            continue
        if not (line.startswith("|") and line.endswith("|")):
            continue

        if all(idx < len(line) and line[idx] == "|" for idx in col_indices):
            cells = [
                line[i + 1:j].strip()
                for i, j in zip(col_indices[:-1], col_indices[1:])
            ]
        else:
            cells = [cell.strip() for cell in line[1:-1].split("|")]
            if len(cells) != len(headers):
                continue

        if not in_new_block and records and cells[0] == "":
            for header, cell in zip(headers, cells):
                if cell:
                    existing = records[-1][header]
                    records[-1][header] = (
                        f"{existing} {cell}".strip() if existing else cell
                    )
        else:
            records.append(dict(zip(headers, cells)))
            in_new_block = False

    return records


def _parse_tab_table(data: str) -> list[dict[str, str]]:
    """Parse tab-separated 'iocage list -h' output."""
    records: list[dict[str, str]] = []
    for raw_line in data.splitlines():
        line = raw_line.strip("\r\n")
        if not line.strip() or "\t" not in line:
            continue
        cells = [cell.strip() for cell in line.split("\t")]
        headers = _TAB_HEADERS.get(len(cells))
        if headers is not None:
            records.append(dict(zip(headers, cells)))
    return records


def _get_jails(data: str) -> dict[str, dict[str, Any]]:
    """Parse 'iocage list [--long] [--template] [--header]' output."""
    if not isinstance(data, str):
        return {}

    cleaned = _strip_ansi(data)
    records = _parse_ascii_table(cleaned)
    if not records and "|" not in cleaned and "\t" in cleaned:
        records = _parse_tab_table(cleaned)

    result: dict[str, dict[str, Any]] = {}
    for item in records:
        name = item.get("name")
        if not name:
            continue

        ip4_raw = item.get("ip4", "-")
        ip4_dict = _parse_ip4(ip4_raw)
        ip4_summary = (
            ",".join(entry_ip["ip"] for entry_ip in ip4_dict["ip4"])
            if ip4_dict["ip4"]
            else "-"
        )

        entry = dict(item)
        entry["ip4"] = ip4_summary
        entry["ip4_dict"] = ip4_dict
        result[name] = entry

    return result


def _get_plugins(data: str) -> dict[str, dict[str, Any]]:
    """Parse 'iocage list --plugins' output."""
    return _get_jails(data)


def _get_releases(data: str) -> list[str]:
    """Parse 'iocage list --release' or 'iocage list --release --header' output."""
    if not isinstance(data, str):
        return []

    cleaned = _strip_ansi(data)
    if "|" in cleaned and "+" in cleaned:
        records = _parse_ascii_table(cleaned)
        if records:
            releases: list[str] = []
            for rec in records:
                val = next(iter(rec.values()), "").strip()
                if val:
                    releases.append(val)
            return releases
        if any(line.strip().startswith("+=") for line in cleaned.splitlines()):
            return []

    return [
        line.strip()
        for line in cleaned.splitlines()
        if line.strip() and not line.strip().startswith(("+", "="))
    ]


_DATASET_HANDLERS = {
    "jails": _get_jails,
    "plugins": _get_plugins,
    "releases": _get_releases,
    "templates": _get_jails,
}


def iocage(data: Any, dataset: str | None = None) -> Any:
    """Parse iocage dataset(s)."""
    if dataset is not None:
        if not isinstance(dataset, str):
            raise AnsibleFilterError(
                f"Option 'dataset' must be a string or None, got {type(dataset).__name__}"
            )
        if dataset not in _DATASET_HANDLERS:
            valid_opts = ", ".join(_DATASET_HANDLERS)
            raise AnsibleFilterError(
                f"Invalid dataset '{dataset}'. Valid choices are: {valid_opts}"
            )
        if not isinstance(data, str):
            raise AnsibleFilterError(
                f"When 'dataset' is specified, input data must be a string, got {type(data).__name__}"
            )
        return _DATASET_HANDLERS[dataset](data)

    if not isinstance(data, Mapping):
        raise AnsibleFilterError(
            f"When 'dataset' is not specified, input data must be a dictionary of datasets, got {type(data).__name__}"
        )

    results: dict[str, Any] = {}
    for key, handler in _DATASET_HANDLERS.items():
        if key in data:
            value = data[key]
            if not isinstance(value, str):
                raise AnsibleFilterError(
                    f"Dataset '{key}' must be a string, got {type(value).__name__}"
                )
            results[key] = handler(value)

    return results


class FilterModule:
    def filters(self) -> dict[str, Any]:
        return {
            "iocage": iocage,
        }
