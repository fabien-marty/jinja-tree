"""Render the documentation of this repository (`make doc`).

The templates also need default values read from the code: they are added to the
context here, with Python, on top of what the configuration file provides.
"""

from jinja_tree import EMBEDDED_EXTENSIONS
from jinja_tree.infra.config import (
    CONTEXT_SOURCES,
    Config,
    DotEnvContextConfig,
    EnvContextConfig,
)
from jinja_tree.infra.controllers.cli_tree import process_tree
from jinja_tree.infra.utils import read_config_file_or_die, setup_logger


def main():
    setup_logger("INFO")
    config = read_config_file_or_die(".jinja-tree.toml")
    process_tree(
        config,
        extra_context={
            "default_config": Config(),
            "default_env_config": EnvContextConfig(),
            "default_dotenv_config": DotEnvContextConfig(),
            "context_sources": list(CONTEXT_SOURCES),
            "embedded_jinja_extensions": EMBEDDED_EXTENSIONS,
        },
    )


if __name__ == "__main__":
    main()
