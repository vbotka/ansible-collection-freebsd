from __future__ import annotations

from collections import OrderedDict
from enum import Enum
from types import MappingProxyType

import pytest
from ansible.errors import AnsibleFilterError
from ansible.parsing.yaml.objects import AnsibleMapping, AnsibleSequence, AnsibleUnicode
from jinja2.runtime import StrictUndefined

from ansible_collections.vbotka.freebsd.plugins.filter.clean_unsafe import clean_unsafe


class Color(str, Enum):
    RED = "red"


class _DummyEncrypted(str):
    __ENCRYPTED__ = True


def test_unwraps_nested_dict_wrappers() -> None:
    raw = {
        "log-server-01": {
            "iocage_basejail": {"__ansible_unsafe": "no"},
            "iocage_hooks": [{"__ansible_unsafe": "-"}],
            "nested": {"__ansible_unsafe": {"__ansible_unsafe": "ok"}},
        }
    }
    res = clean_unsafe(raw)
    assert res == {
        "log-server-01": {
            "iocage_basejail": "no",
            "iocage_hooks": ["-"],
            "nested": "ok",
        }
    }


def test_preserves_multi_key_dict_with_ansible_unsafe_key() -> None:
    raw = {"__ansible_unsafe": "val", "other": {"__ansible_unsafe": "x"}}
    assert clean_unsafe(raw) == {"__ansible_unsafe": "val", "other": "x"}


def test_cleans_dict_keys_and_ansible_wrappers() -> None:
    raw = AnsibleMapping(
        {
            AnsibleUnicode("k1"): AnsibleUnicode("v1"),
            "seq": AnsibleSequence([AnsibleUnicode("a"), ("b", AnsibleUnicode("c"))]),
        }
    )
    res = clean_unsafe(raw)
    assert res == {"k1": "v1", "seq": ["a", ("b", "c")]}
    assert type(res) is dict
    assert all(type(k) is str for k in res)
    assert type(res["k1"]) is str
    assert type(res["seq"]) is list
    assert type(res["seq"][1]) is tuple
    assert type(res["seq"][1][1]) is str


def test_handles_unsafe_bytes_without_corrupting_to_repr() -> None:
    try:
        from ansible.utils.unsafe_proxy import AnsibleUnsafeBytes, AnsibleUnsafeText
    except ImportError:
        pytest.skip("AnsibleUnsafe classes removed")

    raw = {
        "text": AnsibleUnsafeText("hello"),
        "raw_bytes": AnsibleUnsafeBytes(b"hello"),
    }
    res = clean_unsafe(raw)
    if type(res["raw_bytes"]) is not bytes:
        pytest.fail(f"Expected bytes, got {type(res['raw_bytes'])}")
    assert res["raw_bytes"] == b"hello"
    assert res["text"] == "hello"
    assert type(res["text"]) is str


def test_mappings_sets_frozensets_and_non_ansible_subclasses() -> None:
    raw = MappingProxyType(
        OrderedDict(
            [
                ("set", {AnsibleUnicode("x")}),
                ("frozenset", frozenset({AnsibleUnicode("y")})),
                ("enum", Color.RED),
                ("bool", True),
                ("int", 42),
                ("bytes", b"abc"),
            ]
        )
    )
    res = clean_unsafe(raw)
    assert type(res) is dict
    assert res["set"] == {"x"} and type(res["set"]) is set
    assert res["frozenset"] == frozenset({"y"}) and type(res["frozenset"]) is frozenset
    assert res["enum"] is Color.RED
    assert res["bool"] is True
    assert res["int"] == 42 and type(res["int"]) is int
    assert res["bytes"] == b"abc"


def test_undefined_and_encrypted_are_preserved() -> None:
    undef = StrictUndefined(name="missing")
    enc = _DummyEncrypted("secret")
    assert clean_unsafe(undef) is undef
    assert clean_unsafe(enc) is enc


def test_shared_dag_allowed_and_cycle_raises() -> None:
    shared = [{"__ansible_unsafe": "a"}]
    assert clean_unsafe({"one": shared, "two": shared}) == {"one": ["a"], "two": ["a"]}

    cyclic: dict[str, object] = {}
    cyclic["self"] = cyclic
    with pytest.raises(AnsibleFilterError, match="Circular reference"):
        clean_unsafe(cyclic)
