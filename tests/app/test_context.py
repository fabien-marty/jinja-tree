import os
from pathlib import Path

import pytest

from jinja_tree import (
    deep_merge,
    load_dotenv_context,
    load_env_context,
    load_toml_context,
)

DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture()
def fake_env(monkeypatch):
    for name in list(os.environ):
        monkeypatch.delenv(name)
    monkeypatch.setenv("FOO", "BAR")
    monkeypatch.setenv("BAR", "FOO")


def test_env(fake_env):
    assert load_env_context(["F*", "PYTEST_*"]) == {"BAR": "FOO"}
    assert load_env_context(["*"]) == {}


def test_dotenv(tmp_path):
    path = tmp_path / ".env"
    path.write_text("FOO=1\nBAR=2\n")

    assert load_dotenv_context(path, ["F*"]) == {"BAR": "2"}
    assert load_dotenv_context(tmp_path / "missing") == {}
    assert load_dotenv_context("") == {}


def test_toml_file():
    assert load_toml_context([DATA_DIR / "foo.toml"]) == {
        "key1": "value1",
        "key2": "value2",
    }


def test_toml_no_file():
    assert load_toml_context([]) == {}


def test_toml_missing_file(tmp_path):
    with pytest.raises(Exception, match="Failed to read"):
        load_toml_context([tmp_path / "missing.toml"])


def test_deep_merge_nested_dicts():
    base = {"a": 1, "nested": {"x": 10, "y": 20}}
    override = {"b": 2, "nested": {"y": 99, "z": 30}}
    result = deep_merge(base, override)
    assert result == {"a": 1, "b": 2, "nested": {"x": 10, "y": 99, "z": 30}}
    # originals are not mutated
    assert base == {"a": 1, "nested": {"x": 10, "y": 20}}


def test_toml_deep_merge_multiple_files():
    """Merging multiple TOML files should deep-merge nested tables."""
    assert load_toml_context([DATA_DIR / "deep1.toml", DATA_DIR / "deep2.toml"]) == {
        "key1": "value1",
        "key2": "value2",
        "database": {
            "host": "localhost",
            "port": 3306,
            "name": "mydb",
            "options": {
                "timeout": 30,
                "retries": 5,
                "verbose": True,
            },
        },
    }
