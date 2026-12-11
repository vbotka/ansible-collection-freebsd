# Copyright (c) 2026 Vladimir Botka <vbotka@gmail.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

DOCUMENTATION = r"""
name: galaxy_info
short_description: Get metadata from collection galaxy.yml or MANIFEST.json
version_added: 1.0.0
author:
  - Vladimir Botka (@vbotka)
description:
  - Retrieves metadata attributes from a collection's C(MANIFEST.json) or development C(galaxy.yml).
options:
  _terms:
    description:
      - Metadata attribute name(s) to fetch (for example, V(version), V(authors), V(tags)).
      - Use V(all) to get the complete metadata dictionary.
    type: list
    elements: str
    required: true
  collection:
    description:
      - Target collection in C(namespace.name) format.
      - Defaults to the collection that provides this plugin.
    type: str
    version_added: 1.2.0
notes:
  - C(MANIFEST.json) takes precedence over C(galaxy.yml) when both exist.
  - When fetching multiple attributes (especially non-string values such as V(authors) or V(tags)),
    use C(wantlist=True) or C(query()) so Ansible returns a list instead of joining values into a string.
"""

EXAMPLES = r"""
- name: Get the complete metadata dictionary
  ansible.builtin.debug:
    msg: "{{ lookup('vbotka.freebsd.galaxy_info', 'all') }}"

- name: Get the collection version
  ansible.builtin.debug:
    msg: "{{ lookup('vbotka.freebsd.galaxy_info', 'version') }}"

- name: Get multiple attributes as a list
  ansible.builtin.debug:
    msg: "{{ query('vbotka.freebsd.galaxy_info', 'authors', 'version') }}"

- name: Get the version of another installed collection
  ansible.builtin.debug:
    msg: "{{ lookup('vbotka.freebsd.galaxy_info', 'version', collection='ansible.posix') }}"
"""

RETURN = r"""
_raw:
  description:
    - The collection metadata attribute value(s) or dictionary.
  type: raw
  returned: always
"""

import copy
import json
import os
from importlib import import_module
from pathlib import Path
from typing import Any

import yaml

from ansible.errors import AnsibleLookupError
from ansible.plugins.lookup import LookupBase
from ansible.utils.display import Display

display = Display()


class LookupModule(LookupBase):
    def _find_collection_path(self, collection: str | None = None) -> str:
        """Dynamically locate the root directory of the target collection."""
        if collection is not None:
            parts = collection.split(".")
            if len(parts) != 2 or not all(p.isidentifier() for p in parts):
                raise AnsibleLookupError(
                    f"Invalid collection name '{collection}'. Expected 'namespace.name' format."
                )
            collection_pkg = f"ansible_collections.{collection}"
        else:
            # Derive collection package from plugin's module name (e.g., ansible_collections.vbotka.freebsd)
            parts = self.__module__.split(".")
            if len(parts) >= 3 and parts[0] == "ansible_collections":
                collection_pkg = ".".join(parts[:3])
            else:
                # Fallback for direct imports inside a local collection checkout (plugins/lookup/galaxy_info.py)
                resolved_file = Path(__file__).resolve()
                if len(resolved_file.parents) > 2:
                    checkout_root = resolved_file.parents[2]
                    if any((checkout_root / name).is_file() for name in ("MANIFEST.json", "galaxy.yml")):
                        return str(checkout_root)
                collection_pkg = "ansible_collections.vbotka.freebsd"

        try:
            collection_mod = import_module(collection_pkg)
        except ImportError as err:
            raise AnsibleLookupError(
                f"Failed to import collection package '{collection_pkg}': {err}"
            ) from err

        mod_file = getattr(collection_mod, "__file__", None)
        if mod_file:
            collection_root = os.path.dirname(os.path.abspath(mod_file))
        else:
            # PEP 420 namespace packages expose __path__ with __file__ == None
            mod_paths = list(getattr(collection_mod, "__path__", ()) or ())
            if not mod_paths:
                raise AnsibleLookupError(
                    f"Unable to determine filesystem path for collection '{collection_pkg}'."
                )
            collection_root = os.path.abspath(mod_paths[0])

        if not os.path.isdir(collection_root):
            raise AnsibleLookupError(
                f"Resolved collection path '{collection_root}' for '{collection_pkg}' is not a directory."
            )

        return collection_root

    def _load_metadata(self, collection_root: str) -> dict[str, Any]:
        """Load metadata from MANIFEST.json (installed) or galaxy.yml (development)."""
        manifest_path = os.path.join(collection_root, "MANIFEST.json")
        galaxy_path = os.path.join(collection_root, "galaxy.yml")

        # 1. Check for installed collection MANIFEST.json
        if os.path.isfile(manifest_path):
            display.vvvv(f"galaxy_info: loading metadata from '{manifest_path}'")
            try:
                with open(manifest_path, "r", encoding="utf-8") as f:
                    manifest_data = json.load(f)
            except (OSError, json.JSONDecodeError) as err:
                raise AnsibleLookupError(
                    f"Failed to read '{manifest_path}': {err}"
                ) from err

            if not isinstance(manifest_data, dict):
                raise AnsibleLookupError(
                    f"Invalid metadata in '{manifest_path}': expected a JSON object, "
                    f"got {type(manifest_data).__name__}."
                )

            collection_info = manifest_data.get("collection_info")
            data = collection_info if collection_info is not None else manifest_data
            if not isinstance(data, dict):
                raise AnsibleLookupError(
                    f"Invalid 'collection_info' in '{manifest_path}': expected a JSON object, "
                    f"got {type(data).__name__}."
                )
            return data

        # 2. Fall back to galaxy.yml for local development checkouts
        if os.path.isfile(galaxy_path):
            display.vvvv(f"galaxy_info: loading metadata from '{galaxy_path}'")
            try:
                with open(galaxy_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
            except (OSError, yaml.YAMLError) as err:
                raise AnsibleLookupError(
                    f"Failed to read '{galaxy_path}': {err}"
                ) from err

            if data is None:
                return {}
            if not isinstance(data, dict):
                raise AnsibleLookupError(
                    f"Invalid metadata in '{galaxy_path}': expected a YAML mapping, "
                    f"got {type(data).__name__}."
                )
            return data

        raise AnsibleLookupError(
            f"Neither 'MANIFEST.json' nor 'galaxy.yml' was found in '{collection_root}'."
        )

    def run(
        self,
        terms: list[Any],
        variables: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        self.set_options(var_options=variables, direct=kwargs)

        if not terms:
            raise AnsibleLookupError("No attribute specified for 'galaxy_info' lookup.")

        collection = self.get_option("collection")
        collection_root = self._find_collection_path(collection=collection)
        data = self._load_metadata(collection_root)

        result: list[Any] = []
        for attr in terms:
            if not isinstance(attr, str) or not attr:
                raise AnsibleLookupError(
                    f"Attribute name must be a non-empty string, got {type(attr).__name__}: {attr!r}"
                )
            if attr == "all":
                result.append(copy.deepcopy(data))
            elif attr in data:
                result.append(copy.deepcopy(data[attr]))
            else:
                available = ", ".join(sorted(data.keys()))
                raise AnsibleLookupError(
                    f"Unknown collection metadata attribute '{attr}'. Available keys: {available}"
                )

        return result
