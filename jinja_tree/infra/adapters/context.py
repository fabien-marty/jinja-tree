import os
from dataclasses import dataclass, field
from typing import Any

import tomli
from dataclasses_json import DataClassJsonMixin, Undefined
from dotenv import dotenv_values

from jinja_tree.app.config import Config
from jinja_tree.app.context import ContextPort
from jinja_tree.infra.utils import is_fnmatch_ignored

class EnvContextAdapter(ContextPort):
    def __init__(self, config: Config, plugin_config: dict[str, Any]):
        self.config = config
        self.plugin_config = EnvContextConfig.from_dict(plugin_config)

    def get_context(self) -> dict[str, Any]:
        if self.plugin_config.ignores == ["*"]:
            return {}
        return {
            x: y
            for x, y in os.environ.items()
            if not is_fnmatch_ignored(x, self.plugin_config.ignores)
        }


class DotEnvContextAdapter(ContextPort):
    def __init__(self, config: Config, plugin_config: dict[str, Any]):
        self.config = config
        self.plugin_config = DotEnvContextConfig.from_dict(plugin_config)

    def get_context(self) -> dict[str, Any]:
        if not self.plugin_config.path:
            return {}
        if not os.path.isfile(self.plugin_config.path):
            return {}
        if self.plugin_config.ignores == ["*"]:
            return {}
        return {
            x: y
            for x, y in dotenv_values(self.plugin_config.path).items()
            if not is_fnmatch_ignored(x, self.plugin_config.ignores)
        }


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge override into base, returning a new dict.

    When both base and override have a dict value for the same key,
    the dicts are merged recursively instead of the override replacing
    the entire base value.
    """
    result = dict(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


class TOMLContextAdapter(ContextPort):
    def __init__(self, config: Config, plugin_config: dict[str, Any]):
        self.config = config
        self.plugin_config = TOMLContextConfig.from_dict(plugin_config)

    def _get_context_single_path(self, path: str) -> dict[str, Any]:
        try:
            with open(path) as f:
                content = f.read()
        except Exception:
            raise Exception(f"Failed to read {path}")
        try:
            return tomli.loads(content)
        except Exception:
            raise Exception(f"Failed to parse {path}")

    def get_context(self) -> dict[str, Any]:
        res: dict[str, Any] = {}
        for path in self.plugin_config.paths:
            if path:
                res = _deep_merge(res, self._get_context_single_path(path))
        return res
