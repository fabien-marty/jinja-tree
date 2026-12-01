import os
from dataclasses import dataclass, field
from typing import Any

from dataclasses_json import DataClassJsonMixin, Undefined

def make_default_context_plugins() -> list[str]:
    return [
        "jinja_tree.infra.adapters.context.TOMLContextAdapter",
        "jinja_tree.infra.adapters.context.ConfigurationContextAdapter",
        "jinja_tree.infra.adapters.context.EnvContextAdapter",
        "jinja_tree.infra.adapters.context.DotEnvContextAdapter",
    ]


@dataclass
class Config(DataClassJsonMixin):
    # Global config
    extra_search_paths: list[str] = field(default_factory=list)
    jinja_extensions: list[str] = field(default_factory=list)
    strict_undefined: bool = True
    root_dir: str = field(default_factory=os.getcwd)
    disable_embedded_jinja_extensions: bool = False
    verbose: bool = False
    log_level: str = "INFO"
    context_plugins: list[str] = field(default_factory=make_default_context_plugins)

    context_plugins_configs: dict[str, dict[str, Any]] = field(
        init=False, default_factory=dict
    )

    dataclass_json_config = {"undefined": Undefined.RAISE}  # noqa: RUF012

    def __post_init__(self):
        # replaces paths by absolute paths
        self.root_dir = os.path.abspath(self.root_dir)
        self.extra_search_paths = [os.path.abspath(x) for x in self.extra_search_paths]
