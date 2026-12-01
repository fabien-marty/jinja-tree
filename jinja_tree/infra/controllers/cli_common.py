from pathlib import Path
from typing import Annotated

import typer

from jinja_tree.infra.config import Config
from jinja_tree.infra.utils import (
    get_config_file_path,
    log_error_and_die,
    read_config_file_or_die,
    setup_logger,
)

ConfigFileType = Annotated[
    str | None,
    typer.Option(
        help="config file path (default: first '.jinja-tree.toml' file found up from current working dir), can also be see with JINJA_TREE_CONFIG_FILE env var",
        envvar="JINJA_TREE_CONFIG_FILE",
    ),
]
LogLevelType = Annotated[
    str, typer.Option(help="log level (DEBUG, INFO, WARNING or ERROR)")
]

ExtraSearchPathsType = Annotated[
    list[Path] | None,
    typer.Option(help="Search path to jinja (can be used multiple times)"),
]

ExtensionType = Annotated[
    list[str] | None, typer.Option(help="jinja extension to load")
]

ContextSourcesType = Annotated[
    list[str] | None,
    typer.Option(
        help="context source: toml, config, env or dotenv (can be used multiple times, later sources win)"
    ),
]

StrictUndefinedType = Annotated[
    bool | None,
    typer.Option(help="if set, raise an error if a variable does not exist in context"),
]

BlankRunType = Annotated[
    bool,
    typer.Option(
        help="if set, execute a blank run (without modifying or deleting anything)"
    ),
]

DisableEmbeddedExtensionsType = Annotated[
    bool | None, typer.Option(help="disable embedded jinja extensions")
]

VerboseType = Annotated[
    bool,
    typer.Option(
        help="increase verbosity of the DEBUG log level (note: this forces log-level = DEBUG)"
    ),
]


RootDirType = Annotated[Path, typer.Argument(help="root directory")]


def get_config(
    config_file_path: ConfigFileType = None,
    extra_search_path: ExtraSearchPathsType = None,
    strict_undefined: StrictUndefinedType = None,
    jinja_extension: ExtensionType = None,
    disable_embedded_jinja_extensions: DisableEmbeddedExtensionsType = None,
    root_dir: RootDirType | None = None,
    context_sources: ContextSourcesType = None,
    verbose: VerboseType = False,
    log_level: LogLevelType = "INFO",
) -> Config:
    if verbose:
        # Little hack to have a DEBUG log level during the config file reading
        setup_logger("DEBUG")
    if not config_file_path:
        config_file_path = get_config_file_path()
    config = read_config_file_or_die(config_file_path)
    if extra_search_path:
        config.extra_search_paths = [str(x) for x in extra_search_path]
    if strict_undefined is not None:
        config.strict_undefined = strict_undefined
    if jinja_extension:
        config.jinja_extensions = jinja_extension
    if disable_embedded_jinja_extensions is not None:
        config.disable_embedded_jinja_extensions = disable_embedded_jinja_extensions
    if root_dir is not None:
        config.root_dir = str(root_dir)
    if context_sources:
        config.context_sources = context_sources
    config.verbose = verbose
    config.log_level = "DEBUG" if verbose else log_level
    try:
        config.__post_init__()
    except ValueError as e:
        log_error_and_die(str(e))
    return config
