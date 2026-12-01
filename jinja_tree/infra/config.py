import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import jinja2
from dataclasses_json import DataClassJsonMixin, Undefined

from jinja_tree.app.context import (
    load_dotenv_context,
    load_env_context,
    load_toml_context,
)
from jinja_tree.app.renderer import (
    DEFAULT_GENERATED_COMMENT,
    DEFAULT_IGNORE_DIRNAMES,
    DEFAULT_IGNORE_FILENAMES,
    DEFAULT_SUFFIXES,
    Renderer,
    default_environment,
)


@dataclass
class TOMLContextConfig(DataClassJsonMixin):
    paths: list[str] = field(
        default_factory=lambda: [
            x.strip()
            for x in os.environ.get("JINJA_TREE_TOML_CONTEXT_PATHS", "").split(",")
            if x.strip()
        ]
    )
    dataclass_json_config = {"undefined": Undefined.RAISE}  # noqa: RUF012


@dataclass
class EnvContextConfig(DataClassJsonMixin):
    ignores: list[str] = field(default_factory=list)
    dataclass_json_config = {"undefined": Undefined.RAISE}  # noqa: RUF012


@dataclass
class DotEnvContextConfig(DataClassJsonMixin):
    path: str = ".env"
    ignores: list[str] = field(default_factory=list)
    dataclass_json_config = {"undefined": Undefined.RAISE}  # noqa: RUF012


# Name of a context source (and of its [context.<name>] section) => loader.
CONTEXT_SOURCES: dict[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]] = {
    "toml": lambda c: load_toml_context(TOMLContextConfig.from_dict(c).paths),
    "config": lambda c: c,
    "env": lambda c: load_env_context(EnvContextConfig.from_dict(c).ignores),
    "dotenv": lambda c: load_dotenv_context(
        (x := DotEnvContextConfig.from_dict(c)).path, x.ignores
    ),
}
# The sections with a fixed set of keys ([context.config] holds the variables).
CONTEXT_CONFIGS: dict[str, type[DataClassJsonMixin]] = {
    "toml": TOMLContextConfig,
    "env": EnvContextConfig,
    "dotenv": DotEnvContextConfig,
}


@dataclass
class Config(DataClassJsonMixin):
    root_dir: str = field(default_factory=os.getcwd)
    extra_search_paths: list[str] = field(default_factory=list)
    jinja_extensions: list[str] = field(default_factory=list)
    disable_embedded_jinja_extensions: bool = False
    strict_undefined: bool = True
    suffixes: list[str] = field(default_factory=lambda: list(DEFAULT_SUFFIXES))
    ignore_filenames: list[str] = field(
        default_factory=lambda: list(DEFAULT_IGNORE_FILENAMES)
    )
    ignore_dirnames: list[str] = field(
        default_factory=lambda: list(DEFAULT_IGNORE_DIRNAMES)
    )
    replace: bool = True
    delete_original: bool = False
    context_sources: list[str] = field(
        default_factory=lambda: ["toml", "config", "env", "dotenv"]
    )
    context_generated_comment_line1: str = DEFAULT_GENERATED_COMMENT[0]
    context_generated_comment_line2: str = DEFAULT_GENERATED_COMMENT[1]
    verbose: bool = False
    log_level: str = "INFO"

    # The [context.<source>] sections of the configuration file.
    context_configs: dict[str, dict[str, Any]] = field(init=False, default_factory=dict)

    dataclass_json_config = {"undefined": Undefined.RAISE}  # noqa: RUF012

    def __post_init__(self):
        unknown = set(self.context_sources) - set(CONTEXT_SOURCES)
        if unknown:
            raise ValueError(
                f"unknown context sources: {sorted(unknown)} (known: {list(CONTEXT_SOURCES)})"
            )

    def make_renderer(self) -> Renderer:
        environment = default_environment(
            self.extra_search_paths,
            self.jinja_extensions,
            embedded_extensions=not self.disable_embedded_jinja_extensions,
            undefined=jinja2.StrictUndefined
            if self.strict_undefined
            else jinja2.Undefined,
        )
        return Renderer(
            Path(self.root_dir),
            environment,
            (
                self.context_generated_comment_line1,
                self.context_generated_comment_line2,
            ),
        )

    def load_context(self) -> dict[str, Any]:
        """Merge the context sources, in order: later sources win."""
        res: dict[str, Any] = {}
        for name in self.context_sources:
            res = {**res, **CONTEXT_SOURCES[name](self.context_configs.get(name, {}))}
        return res
