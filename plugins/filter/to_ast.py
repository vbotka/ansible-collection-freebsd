# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ansible.errors import AnsibleFilterError, AnsibleFilterTypeError
from ansible.module_utils.common.text.converters import to_text

DOCUMENTATION = r"""
name: to_ast
short_description: Converts YAML dictionary or list structure to Crossplane AST
version_added: "1.0.0"
author:
  - Vladimir Botka (@vbotka)
description:
  - Converts a YAML dictionary or list of dictionaries into a Crossplane-compatible
    list of AST (Abstract Syntax Tree) directive objects for NGINX configuration
    generation via C(crossplane.build()).
positional: _input
options:
  _input:
    description:
      - A YAML dictionary or list of dictionaries representing an NGINX configuration structure.
    type: raw
    required: true
  on_off:
    description:
      - Convert YAML boolean values (C(true)/C(false), C(on)/C(off), C(yes)/C(no))
        to NGINX C(on)/C(off) strings instead of C(true)/C(false).
    type: bool
    default: true
"""

EXAMPLES = r"""
---
# Example 1: Standard dictionary configuration
nginx_conf:
  "#": "Main NGINX configuration"
  worker_processes: auto
  gzip: true
  events:
    worker_connections: 1024
  http:
    include:
      - /etc/nginx/mime.types
    server:
      listen: ['80']
      server_name: ['example.com', 'www.example.com']
      location /:
        return: ['200', 'Hello from Crossplane!']
      location ~* \.(jpg|png)$:
        expires: 30d
      location "/path with spaces":
        internal: null

result: "{{ nginx_conf | vbotka.freebsd.to_ast }}"

# Example 2: Repeated blocks and repeated directives
nginx_conf_multi:
  http:
    server:
      - listen: ['80']
        server_name: ['example.com']
        add_header:
          - ['X-Frame-Options', 'SAMEORIGIN']
          - ['X-Content-Type-Options', 'nosniff']
      - listen: ['443', 'ssl']
        server_name: ['secure.example.com']

result_multi: "{{ nginx_conf_multi | vbotka.freebsd.to_ast }}"
"""

RETURN = r"""
_value:
  description:
    - Crossplane AST list representing the NGINX configuration.
  type: list
  elements: dict
  returned: always
"""


def _is_sequence(value: Any) -> bool:
    """Return True if value is a non-string/bytes Sequence."""
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray))


def _format_scalar(value: Any, *, on_off: bool = True) -> str:
    """Format a scalar argument into an NGINX-safe string."""
    if isinstance(value, bool):
        if on_off:
            return "on" if value else "off"
        return "true" if value else "false"
    if value is None:
        raise AnsibleFilterTypeError("Argument list cannot contain null/None values.")
    if isinstance(value, Mapping) or _is_sequence(value):
        raise AnsibleFilterTypeError(
            f"Expected scalar directive argument, got {type(value).__name__}."
        )
    if isinstance(value, bytes):
        return to_text(value, errors="surrogate_or_strict")
    return str(value)


def _split_key(key: Any, *, on_off: bool = True) -> list[str]:
    """Tokenize a directive key while preserving quotes and unquoted regex backslashes."""
    if isinstance(key, bool):
        return [_format_scalar(key, on_off=on_off)]
    if key is None or isinstance(key, Mapping) or _is_sequence(key):
        raise AnsibleFilterTypeError(
            f"Directive key must be a scalar, got {type(key).__name__}."
        )

    key_str = to_text(key, errors="surrogate_or_strict") if isinstance(key, bytes) else str(key)

    # Preserve explicit empty string keys (valid in NGINX `map` blocks: `"" value;`).
    if key_str == "":
        return [""]
    if not key_str.strip():
        raise AnsibleFilterError("Directive key cannot be whitespace-only.")

    tokens: list[str] = []
    buf: list[str] = []
    in_token = False
    quote: str | None = None
    i = 0
    n = len(key_str)

    while i < n:
        ch = key_str[i]
        if quote is not None:
            if ch == "\\" and i + 1 < n and key_str[i + 1] in (quote, "\\"):
                buf.append(key_str[i + 1])
                i += 2
                continue
            if ch == quote:
                tokens.append("".join(buf))
                buf.clear()
                quote = None
                in_token = False
                i += 1
                continue
            buf.append(ch)
            i += 1
        else:
            if ch.isspace():
                if in_token:
                    tokens.append("".join(buf))
                    buf.clear()
                    in_token = False
                i += 1
            elif ch in ('"', "'") and not in_token:
                quote = ch
                in_token = True
                i += 1
            else:
                buf.append(ch)
                in_token = True
                i += 1

    if quote is not None:
        raise AnsibleFilterError(f"Unclosed {quote} quote in directive key: {key_str!r}")
    if in_token:
        tokens.append("".join(buf))

    return tokens


def _format_comment(text: str) -> list[dict[str, Any]]:
    """Build Crossplane comment AST node(s), splitting multiline comments safely."""
    lines = text.splitlines() or [""]
    nodes: list[dict[str, Any]] = []
    for line in lines:
        # Crossplane prepends "#" directly to stmt["comment"] on build().
        comment = f" {line}" if line and not line[0].isspace() else line
        nodes.append({"directive": "#", "args": [], "comment": comment})
    return nodes


def _process_comment(key_str: str, value: Any, *, on_off: bool = True) -> list[dict[str, Any]]:
    """Convert a '#' comment key/value entry into Crossplane comment node(s)."""
    inline = key_str[1:].lstrip() if len(key_str) > 1 else ""

    if value is None:
        return _format_comment(inline)
    if isinstance(value, Mapping):
        raise AnsibleFilterTypeError("Comment directive '#' cannot have a mapping value.")
    if _is_sequence(value):
        nodes: list[dict[str, Any]] = []
        if inline:
            nodes.extend(_format_comment(inline))
        for item in value:
            nodes.extend(_format_comment(_format_scalar(item, on_off=on_off)))
        return nodes

    scalar = _format_scalar(value, on_off=on_off)
    text = f"{inline}: {scalar}" if inline else scalar
    return _format_comment(text)


def _process_item(key: Any, value: Any, *, on_off: bool = True) -> list[dict[str, Any]]:
    """Process an individual directive or block entry into Crossplane AST nodes."""
    if isinstance(key, (str, bytes)):
        key_text = to_text(key, errors="surrogate_or_strict") if isinstance(key, bytes) else str(key)
        if key_text.startswith("#"):
            return _process_comment(key_text, value, on_off=on_off)

    parts = _split_key(key, on_off=on_off)
    directive = parts[0]
    base_args = parts[1:]

    # Case 1: Single nested block
    if isinstance(value, Mapping):
        return [{
            "directive": directive,
            "args": base_args,
            "block": to_ast(value, on_off=on_off),
        }]

    # Case 2: Sequence (repeated blocks, repeated directives, or argument list)
    if _is_sequence(value):
        if any(isinstance(item, Mapping) or _is_sequence(item) for item in value):
            nodes: list[dict[str, Any]] = []
            for item in value:
                if isinstance(item, Mapping):
                    nodes.append({
                        "directive": directive,
                        "args": list(base_args),
                        "block": to_ast(item, on_off=on_off),
                    })
                elif _is_sequence(item):
                    args = list(base_args) + [_format_scalar(a, on_off=on_off) for a in item]
                    nodes.append({"directive": directive, "args": args})
                elif item is None:
                    nodes.append({"directive": directive, "args": list(base_args)})
                else:
                    args = list(base_args) + [_format_scalar(item, on_off=on_off)]
                    nodes.append({"directive": directive, "args": args})
            return nodes

        # Single directive with flat argument list: `server_name: ['a.com', 'b.com']`
        args = list(base_args) + [_format_scalar(a, on_off=on_off) for a in value]
        return [{"directive": directive, "args": args}]

    # Case 3: Directive with a single scalar argument or no argument (None)
    args = list(base_args)
    if value is not None:
        args.append(_format_scalar(value, on_off=on_off))

    return [{"directive": directive, "args": args}]


def to_ast(
    data: Mapping[Any, Any] | Sequence[Any],
    on_off: bool = True,
) -> list[dict[str, Any]]:
    """Transform a YAML structure (mapping or sequence of mappings) to Crossplane AST."""
    ast: list[dict[str, Any]] = []

    if isinstance(data, Mapping):
        for key, value in data.items():
            ast.extend(_process_item(key, value, on_off=on_off))
        return ast

    if _is_sequence(data):
        for item in data:
            if not isinstance(item, Mapping):
                raise AnsibleFilterTypeError(
                    f"List items in configuration root must be mappings, got {type(item).__name__}."
                )
            ast.extend(to_ast(item, on_off=on_off))
        return ast

    raise AnsibleFilterTypeError(
        f"to_ast requires a mapping or sequence of mappings, got {type(data).__name__}."
    )


class FilterModule:
    """Ansible filter plugin for converting YAML structures into Crossplane AST."""

    def filters(self) -> dict[str, Any]:
        return {
            "to_ast": to_ast,
        }
