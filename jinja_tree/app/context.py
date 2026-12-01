"""Load template variables from TOML files, dotenv files and the environment."""

import os
from collections.abc import Iterable, Mapping
from fnmatch import fnmatch
from typing import Any

import tomli
from dotenv import dotenv_values


def deep_merge(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    """Merge `override` into a copy of `base`, merging nested dicts recursively."""
    result = dict(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_toml_context(paths: Iterable[str | os.PathLike[str]]) -> dict[str, Any]:
    """Read TOML files and deep-merge them, later files winning.

    Raises:
        Exception: A file can't be read or parsed.
    """
    res: dict[str, Any] = {}
    for path in paths:
        try:
            with open(path) as f:
                content = f.read()
        except Exception:
            raise Exception(f"Failed to read {path}")
        try:
            res = deep_merge(res, tomli.loads(content))
        except Exception:
            raise Exception(f"Failed to parse {path}")
    return res


def load_dotenv_context(
    path: str | os.PathLike[str], ignores: Iterable[str] = ()
) -> dict[str, Any]:
    """Read a dotenv file, skipping names matching an fnmatch pattern of `ignores`.

    A missing file (or an empty path) gives an empty context.
    """
    if not path or not os.path.isfile(path):
        return {}
    return _without(dotenv_values(path), ignores)


def load_env_context(ignores: Iterable[str] = ()) -> dict[str, Any]:
    """Read the environment, skipping names matching an fnmatch pattern of `ignores`."""
    return _without(os.environ, ignores)


def _without(values: Mapping[str, Any], ignores: Iterable[str]) -> dict[str, Any]:
    ignores = tuple(ignores)
    return {x: y for x, y in values.items() if not any(fnmatch(x, i) for i in ignores)}
