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


ENV_CONTEXT_ADAPTER_DEFAULT_IGNORES: list[str] = []
DOTENV_CONTEXT_ADAPTER_DEFAULT_PATH = ".env"
DOTENV_CONTEXT_ADAPTER_DEFAULT_IGNORES: list[str] = []


REPLACE_DEFAULT = True
DELETE_ORIGINAL_DEFAULT = False


@dataclass
class EnvContextConfig(DataClassJsonMixin):
    ignores: list[str] = field(
        default_factory=lambda: list(ENV_CONTEXT_ADAPTER_DEFAULT_IGNORES)
    )
    dataclass_json_config = {"undefined": Undefined.RAISE}  # noqa: RUF012


@dataclass
class DotEnvContextConfig(DataClassJsonMixin):
    path: str = DOTENV_CONTEXT_ADAPTER_DEFAULT_PATH
    ignores: list[str] = field(
        default_factory=lambda: list(DOTENV_CONTEXT_ADAPTER_DEFAULT_IGNORES)
    )
    dataclass_json_config = {"undefined": Undefined.RAISE}  # noqa: RUF012

    def __post_init__(self):
        self.path = os.path.abspath(self.path)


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

    def __post_init__(self):
        self.paths = [os.path.abspath(x) for x in self.paths]


class ConfigurationContextAdapter(ContextPort):
    def __init__(self, config: Config, plugin_config: dict[str, Any]):
        self.config = config
        self.plugin_config = plugin_config

    def get_context(self) -> dict[str, Any]:
        return self.plugin_config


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

    def __init__(self, config: Config, plugin_config: dict[str, Any]):
        self.config = config
        self.plugin_config = plugin_config
        self.extensions = plugin_config.get("extensions", DEFAULT_EXTENSIONS)
        self.filename_ignores = plugin_config.get(
            "filename_ignores", FILENAME_IGNORES_DEFAULT
        )
        self.dirname_ignores = plugin_config.get(
            "dirname_ignores", DIRNAME_IGNORES_DEFAULT
        )
        self.replace = plugin_config.get("replace", REPLACE_DEFAULT)
        self.delete_original = plugin_config.get(
            "delete_original", DELETE_ORIGINAL_DEFAULT
        )


class ContextService:
    """This service is responsible for retrieving the Jinja context to apply.

    It's a kind of proxy object on ContextPort adapters to factorize some common logic.

    Attributes:
        config: The configuration object.
        adapters: The ContextPort adapters to use.

    """

    def __init__(self, config: Config, adapters: list[ContextPort]):
        self.config = config
        self.adapters = adapters
        self.comment_line1_template = self.config.context_generated_comment_line1
        self.comment_line2_template = self.config.context_generated_comment_line2
        if self.config.verbose:
            dump("initial context", self.get_context())

    def get_context(self, absolute_path: str | None = None) -> dict[str, Any]:
        """
        Retrieve the Jinja context to apply.

        Note: it can depends on the current working directory (CWD).

        Returns:
            The context dictionary.

        """
        res: dict[str, Any] = {}
        for adapter in self.adapters:
            res = {**res, **adapter.get_context()}
        self.add_extra_keys_to_context(res, absolute_path=absolute_path)
        return res
