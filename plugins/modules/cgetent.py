# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

DOCUMENTATION = r'''
---
module: cgetent
short_description: A BSD cgetent capability database parser
description:
  - Runs capability database queries on BSD systems against files like C(/etc/login.conf),
    C(/etc/printcap), or C(/etc/termcap).
  - Similar to M(ansible.builtin.getent), results are registered in the C(ansible_facts) namespace.
  - Recognizes string (C(=)), numeric (C(#)), boolean (bare name), commented out (C(.) prefix),
    and absent/cancelled (C(@) suffix) capability types, and optionally resolves C(tc=)
    table-continuation inheritance per C(getcap(3)).
version_added: "1.1.0"
author:
  - Vladimir Botka (@vbotka)
options:
  database:
    description:
      - The capability file or database path to query (e.g., C(/etc/login.conf)).
    type: path
    required: true
  key:
    description:
      - Key or record alias to look up (e.g., V(default), V(staff), V(daemon), V(russian)).
      - If omitted, all records found in the capability database will be retrieved.
    type: str
  split:
    description:
      - Character used to separate sub-values in string capabilities (e.g., V(,) in environment variables).
    type: str
  fail_key:
    description:
      - If set to V(true), the module will fail if the requested O(key) is not found.
      - If set to V(false), a missing key will be set to V(null).
    type: bool
    default: true
  resolve_tc:
    description:
      - If set to V(true), recursively resolve C(tc=) (table continuation) inheritance
        following BSD C(cgetent(3)) semantics.
      - If set to V(false), return raw records with C(tc) preserved unexpanded.
    type: bool
    default: true
'''

EXAMPLES = r'''
- name: Fetch default login class attributes from /etc/login.conf
  vbotka.freebsd.cgetent:
    database: /etc/login.conf
    key: default

- name: Debug retrieved login.conf records
  ansible.builtin.debug:
    var: ansible_facts.cgetent['default']

- name: Retrieve printcap entries and do not fail on missing key
  vbotka.freebsd.cgetent:
    database: /etc/printcap
    key: lp
    fail_key: false

- name: Fetch all records from /etc/login.conf without expanding tc= inheritance
  vbotka.freebsd.cgetent:
    database: /etc/login.conf
    resolve_tc: false
'''

RETURN = r'''
ansible_facts:
  description: Facts populated with retrieved capability database records.
  returned: always
  type: dict
  contains:
    cgetent:
      description: Dictionary mapping queried record keys to their capability key-value pairs.
      returned: always
      type: dict
      sample:
        default:
          passwd_format: sha512
          umask: "022"
          ignorenologin: true
'''

import os
import re
from typing import Any

from ansible.module_utils.basic import AnsibleModule

_SIMPLE_ESCAPES = {
    ":": ":",
    "c": ":",
    "\\": "\\",
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "b": "\b",
    "f": "\f",
    "e": "\x1b",
    "E": "\x1b",
    "^": "^",
}

_OCTAL_RE = re.compile(r"^[+-]?0[0-7]+$")


def _has_trailing_continuation(text: str) -> bool:
    """Return True if text ends with an unescaped backslash."""
    backslashes = len(text) - len(text.rstrip("\\"))
    return (backslashes % 2) == 1


def _split_unescaped_colons(text: str) -> list[str]:
    """Split a capability record on colons not preceded by an odd number of backslashes."""
    parts: list[str] = []
    buf: list[str] = []
    escaped = False

    for ch in text:
        if escaped:
            buf.append(ch)
            escaped = False
        elif ch == "\\":
            buf.append(ch)
            escaped = True
        elif ch == ":":
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)

    parts.append("".join(buf))
    return parts


def _unescape_cap_string(value: str) -> str:
    """Decode BSD getcap(3) backslash escape sequences in a string capability."""
    out: list[str] = []
    i = 0
    length = len(value)

    while i < length:
        ch = value[i]
        if ch != "\\" or i + 1 >= length:
            out.append(ch)
            i += 1
            continue

        nxt = value[i + 1]
        if nxt in _SIMPLE_ESCAPES:
            out.append(_SIMPLE_ESCAPES[nxt])
            i += 2
        elif "0" <= nxt <= "7":
            # Up to 3 octal digits (\ddd)
            end = i + 2
            while end < min(i + 4, length) and "0" <= value[end] <= "7":
                end += 1
            out.append(chr(int(value[i + 1:end], 8)))
            i = end
        else:
            out.append(nxt)
            i += 2

    return "".join(out)


def _parse_number(raw: str) -> int | str:
    """Parse BSD cgetnum(3) numeric capability (decimal, 0x hex, or 0 octal)."""
    val = raw.strip()
    if not val:
        return val
    try:
        if val.startswith(("0x", "0X", "+0x", "+0X", "-0x", "-0X")):
            return int(val, 16)
        if _OCTAL_RE.match(val):
            return int(val, 8)
        return int(val, 10)
    except ValueError:
        return val


def _read_logical_records(filepath: str) -> list[str]:
    """Read a BSD capability file into logical (continuation-joined) record strings."""
    logical_records: list[str] = []
    current_parts: list[str] = []
    expect_continuation = False

    with open(filepath, "r", encoding="utf-8", errors="replace") as fh:
        for raw_line in fh:
            line = raw_line.rstrip("\r\n")
            stripped = line.strip()

            # Comment lines are ignored even inside continuations
            if stripped.startswith("#"):
                continue

            if not stripped:
                if current_parts and not expect_continuation:
                    logical_records.append("".join(current_parts))
                    current_parts = []
                continue

            is_indented = line[0] in (" ", "\t")
            continues = expect_continuation or (is_indented and bool(current_parts))

            if not continues and current_parts:
                logical_records.append("".join(current_parts))
                current_parts = []

            has_cont = _has_trailing_continuation(stripped)
            piece = stripped[:-1].rstrip() if has_cont else stripped
            if piece:
                current_parts.append(piece)
            expect_continuation = has_cont

    if current_parts:
        logical_records.append("".join(current_parts))

    return logical_records


def _parse_capability_items(
    items: list[str],
) -> tuple[dict[str, Any], list[str]]:
    """Parse colon-separated capability items into (capabilities, tc_targets)."""
    caps: dict[str, Any] = {}
    tc_targets: list[str] = []

    for raw_item in items:
        item = raw_item.strip()
        if not item:
            continue

        # Commented-out capability (starts with '.')
        if item.startswith("."):
            continue

        eq_idx = item.find("=")
        hash_idx = item.find("#")

        # Determine whether '=' or '#' appears first (if either)
        is_string = eq_idx != -1 and (hash_idx == -1 or eq_idx < hash_idx)
        is_number = hash_idx != -1 and (eq_idx == -1 or hash_idx < eq_idx)

        if is_string:
            k = item[:eq_idx].strip()
            v = _unescape_cap_string(item[eq_idx + 1:].strip())
            if not k:
                continue
            if k == "tc":
                if v:
                    tc_targets.append(v)
            elif k not in caps:
                # Per cgetent(3), first occurrence wins
                caps[k] = v
        elif is_number:
            k = item[:hash_idx].strip()
            v = item[hash_idx + 1:].strip()
            if k and k not in caps:
                caps[k] = _parse_number(v)
        elif item.endswith("@"):
            k = item[:-1].strip()
            if k and k not in caps:
                caps[k] = False
        else:
            if item not in caps:
                caps[item] = True

    return caps, tc_targets


def _resolve_tc_records(
    raw_records: dict[str, dict[str, Any]],
    tc_map: dict[str, list[str]],
    alias_map: dict[str, str],
    warnings: list[str],
) -> dict[str, dict[str, Any]]:
    """Recursively expand tc= table continuations with cycle detection."""
    resolved_cache: dict[str, dict[str, Any]] = {}

    def resolve_one(rec_key: str, stack: set[str]) -> dict[str, Any]:
        if rec_key in resolved_cache:
            return resolved_cache[rec_key]

        merged = dict(raw_records[rec_key])
        stack.add(rec_key)

        for target in tc_map.get(rec_key, []):
            target_key = alias_map.get(target)
            if target_key is None:
                warnings.append(
                    f"Unresolved tc='{target}' referenced by record '{rec_key}'"
                )
                continue
            if target_key in stack:
                warnings.append(
                    f"Cyclic tc='{target}' detected while resolving record '{rec_key}'"
                )
                continue

            parent_caps = resolve_one(target_key, stack)
            for cap_k, cap_v in parent_caps.items():
                if cap_k not in merged:
                    merged[cap_k] = cap_v

        stack.remove(rec_key)
        resolved_cache[rec_key] = merged
        return merged

    for key in raw_records:
        resolve_one(key, set())

    return resolved_cache


def _apply_split(
    records: dict[str, dict[str, Any]],
    split_char: str,
) -> dict[str, dict[str, Any]]:
    """Split string capability values on split_char."""
    result: dict[str, dict[str, Any]] = {}
    for rec_key, caps in records.items():
        new_caps: dict[str, Any] = {}
        for k, v in caps.items():
            if isinstance(v, str):
                new_caps[k] = [part.strip() for part in v.split(split_char)]
            else:
                new_caps[k] = v
        result[rec_key] = new_caps
    return result


def parse_capability_file(
    filepath: str,
    split_char: str | None = None,
    resolve_tc: bool = True,
) -> tuple[dict[str, dict[str, Any]], dict[str, str], list[str]]:
    """Parse a BSD capability database file (getcap(3) / login.conf format).
    Returns (records, alias_map, warnings).
    """
    raw_records: dict[str, dict[str, Any]] = {}
    tc_map: dict[str, list[str]] = {}
    alias_map: dict[str, str] = {}
    warnings: list[str] = []

    for logical in _read_logical_records(filepath):
        fields = _split_unescaped_colons(logical)
        header = fields[0].strip()
        if not header:
            continue

        caps, tc_targets = _parse_capability_items(fields[1:])

        if not resolve_tc and tc_targets:
            caps["tc"] = tc_targets[0] if len(tc_targets) == 1 else tc_targets

        if header not in raw_records:
            raw_records[header] = caps
            tc_map[header] = tc_targets
            alias_map[header] = header
            for alias in header.split("|"):
                clean_alias = alias.strip()
                if clean_alias and clean_alias not in alias_map:
                    alias_map[clean_alias] = header

    if resolve_tc:
        records = _resolve_tc_records(raw_records, tc_map, alias_map, warnings)
    else:
        records = raw_records

    if split_char:
        records = _apply_split(records, split_char)

    return records, alias_map, warnings


def run_module() -> None:
    module_args = dict(
        database=dict(type="path", required=True),
        key=dict(type="str", required=False, default=None, no_log=False),
        split=dict(type="str", required=False, default=None),
        fail_key=dict(type="bool", default=True),
        resolve_tc=dict(type="bool", default=True),
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
    )

    database: str = module.params["database"]
    key: str | None = module.params["key"]
    split_char: str | None = module.params["split"]
    fail_key: bool = module.params["fail_key"]
    resolve_tc: bool = module.params["resolve_tc"]

    if not os.path.isfile(database):
        module.fail_json(msg=f"Capability database file not found: {database}")

    try:
        all_records, alias_map, warnings = parse_capability_file(
            database,
            split_char=split_char,
            resolve_tc=resolve_tc,
        )
    except OSError as exc:
        module.fail_json(msg=f"Failed to read {database}: {exc}")

    for warning in warnings:
        module.warn(f"{database}: {warning}")

    results: dict[str, Any] = {}
    if key is not None:
        canonical = alias_map.get(key)
        if canonical is not None:
            results[key] = all_records[canonical]
        elif fail_key:
            module.fail_json(
                msg=f"Key '{key}' not found in capability database '{database}'"
            )
        else:
            results[key] = None
    else:
        results = all_records

    module.exit_json(
        changed=False,
        ansible_facts=dict(cgetent=results),
    )


def main() -> None:
    run_module()


if __name__ == "__main__":
    main()
