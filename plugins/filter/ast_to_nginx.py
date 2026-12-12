# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ansible.errors import AnsibleFilterError, AnsibleFilterTypeError
from ansible.module_utils.basic import missing_required_lib

try:
    import crossplane
    HAS_CROSSPLANE = True
    CROSSPLANE_IMPORT_ERROR: ImportError | None = None
except ImportError as err:
    HAS_CROSSPLANE = False
    CROSSPLANE_IMPORT_ERROR = err

DOCUMENTATION = r"""
name: ast_to_nginx
short_description: Converts AST list to NGINX config
version_added: "1.0.0"
author:
  - Vladimir Botka (@vbotka)
requirements:
  - crossplane
description:
  - Converts a Crossplane AST (Abstract Syntax Tree) list into NGINX configuration text.
positional: _input, indent, tabs, header
options:
  _input:
    description:
      - Crossplane AST list of directive dictionaries.
    type: list
    elements: dict
    required: true
  indent:
    description:
      - Number of spaces to use for indentation when C(tabs) is C(false).
    type: int
    default: 4
  tabs:
    description:
      - Whether to use tabs instead of spaces for indentation.
    type: bool
    default: false
  header:
    description:
      - Whether to prepend the Crossplane generated header comment.
    type: bool
    default: false
  trailing_newline:
    description:
      - Whether to append a trailing newline to non-empty output.
    type: bool
    default: false
"""

EXAMPLES = r"""
---
nginx_conf:
  worker_processes: ['auto']
  events:
    worker_connections: ['1024']
  http:
    include: ['/etc/nginx/mime.types']
    server:
      listen: ['80']
      server_name: ['example.com', 'www.example.com']
      location /:
        return: ['200', 'Hello from Crossplane!']

nginx_ast: "{{ nginx_conf | vbotka.freebsd.to_ast }}"

result: "{{ nginx_ast | vbotka.freebsd.ast_to_nginx }}"
result_tabs: "{{ nginx_ast | vbotka.freebsd.ast_to_nginx(tabs=true, trailing_newline=true) }}"
"""

RETURN = r"""
_value:
  description:
    - Rendered NGINX configuration text.
    - An empty string if the input AST list is empty and C(header) is C(false).
  type: str
  returned: always
"""


def _is_sequence(value: Any) -> bool:
    """Return True if value is a non-string/bytes Sequence."""
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray))


def _normalize_node(node: Any, index: int) -> dict[str, Any]:
    """Validate and normalize an AST node into plain Python structures for crossplane."""
    if not isinstance(node, Mapping):
        raise AnsibleFilterTypeError(
            f"AST item at index {index} must be a mapping, got {type(node).__name__}."
        )

    directive = node.get("directive")
    if not isinstance(directive, str) or not directive:
        raise AnsibleFilterError(
            f"AST item at index {index} must contain a non-empty string 'directive' key."
        )

    normalized: dict[str, Any] = dict(node)
    normalized["directive"] = str(directive)

    if "args" not in normalized or normalized["args"] is None:
        normalized["args"] = []
    elif _is_sequence(normalized["args"]):
        normalized["args"] = [str(arg) for arg in normalized["args"]]
    else:
        raise AnsibleFilterTypeError(
            f"AST 'args' for directive {directive!r} must be a sequence, "
            f"got {type(normalized['args']).__name__}."
        )

    if "comment" in normalized and normalized["comment"] is not None:
        if not isinstance(normalized["comment"], str):
            raise AnsibleFilterTypeError(
                f"AST 'comment' for directive {directive!r} must be a string, "
                f"got {type(normalized['comment']).__name__}."
            )
        normalized["comment"] = str(normalized["comment"])

    if "block" in normalized and normalized["block"] is not None:
        block = normalized["block"]
        if not _is_sequence(block):
            raise AnsibleFilterTypeError(
                f"AST 'block' for directive {directive!r} must be a sequence, "
                f"got {type(block).__name__}."
            )
        normalized["block"] = [
            _normalize_node(child, child_idx) for child_idx, child in enumerate(block)
        ]

    return normalized


def ast_to_nginx(
    data: Sequence[Mapping[str, Any]],
    indent: int = 4,
    tabs: bool = False,
    header: bool = False,
    *,
    trailing_newline: bool = False,
) -> str:
    """Convert a Crossplane AST sequence to NGINX configuration syntax."""
    if not HAS_CROSSPLANE:
        raise AnsibleFilterError(
            missing_required_lib("crossplane"),
            orig_exc=CROSSPLANE_IMPORT_ERROR,
        )

    if isinstance(indent, bool) or not isinstance(indent, int) or indent < 0:
        raise AnsibleFilterError(f"'indent' must be a non-negative integer, got {indent!r}.")
    if not isinstance(tabs, bool):
        raise AnsibleFilterTypeError(f"'tabs' must be a boolean, got {type(tabs).__name__}.")
    if not isinstance(header, bool):
        raise AnsibleFilterTypeError(f"'header' must be a boolean, got {type(header).__name__}.")
    if not isinstance(trailing_newline, bool):
        raise AnsibleFilterTypeError(
            f"'trailing_newline' must be a boolean, got {type(trailing_newline).__name__}."
        )

    if not _is_sequence(data):
        raise AnsibleFilterTypeError(
            f"ast_to_nginx requires a sequence of AST directive mappings, got {type(data).__name__}."
        )

    normalized_ast = [_normalize_node(node, idx) for idx, node in enumerate(data)]

    try:
        config = crossplane.build(normalized_ast, indent=indent, tabs=tabs, header=header)
    except Exception as err:
        raise AnsibleFilterError(
            f"Failed to build NGINX config from AST: {err}",
            orig_exc=err,
        ) from err

    if trailing_newline and config and not config.endswith("\n"):
        config += "\n"

    return config


class FilterModule:
    """Ansible filter plugin for rendering Crossplane AST into NGINX config."""

    def filters(self) -> dict[str, Any]:
        return {
            "ast_to_nginx": ast_to_nginx,
        }
