import json
import os
import sys

import dataclasses_json
import stlog
import tomli

from jinja_tree.infra.config import CONTEXT_CONFIGS, CONTEXT_SOURCES, Config

try:
    from rich import print as rprint
except ImportError:
    rprint = None  # type: ignore

SYSTEM_CONFIG_PATH = "/etc/jinja-tree.toml"

logger = stlog.getLogger("jinja-tree")


def get_config_file_path(
    cli_option: str | None = None, cwd: str | None = None
) -> str | None:
    """
    Get the path to the configuration file.

    - if the CLI option is set, it is returned immediately (note: can be set by JINJA_TREE_CONFIG_FILE env var)
    - else, we will try to find it in the current working directory
        or in the parent directory (recursively).

    Args:
        cli_option: The configuration file path provided via CLI
            (if set, the function returns this value immediately)
        cwd: The current working directory (if not set, the current working directory is used)

    Returns:
        The path to the configuration file, or None if not found.

    """
    if cli_option is not None:
        logger.debug(f"config file path read from CLI: {cli_option}")
        return cli_option
    if cwd is None:
        cwd = os.getcwd()
        logger.debug(f"cwd: {cwd}")
    else:
        cwd = os.path.abspath(cwd)
    path = os.path.join(cwd, ".jinja-tree.toml")
    logger.debug(f"Try to read {path}... as config file")
    if os.path.isfile(path):
        logger.debug(f"Config file path found in: {path}")
        return os.path.abspath(path)
    parent_path = os.path.dirname(cwd)
    if parent_path == cwd:
        # we are done
        # let's try the system config path?
        logger.debug(f"Try to read {SYSTEM_CONFIG_PATH}... as config file")
        if os.path.isfile(SYSTEM_CONFIG_PATH):
            logger.debug(f"Config file path found in: {SYSTEM_CONFIG_PATH}")
            return SYSTEM_CONFIG_PATH
        logger.debug("No config file found")
        return None
    return get_config_file_path(cwd=parent_path)


def setup_logger(log_level: str | None = None):
    if log_level is None:
        log_level = "INFO"
    stlog.setup(level=log_level)


def log_error_and_die(*args, **kwargs):
    setup_logger()  # as we are not that logging is setup at this point
    logger.error(*args, **kwargs)
    sys.exit(1)


def read_config_file_or_die(config_file_path: str | None) -> Config:
    if config_file_path is None:
        return Config()
    with stlog.LogContext.bind(config_file_path=config_file_path):
        try:
            with open(config_file_path, "rb") as f:
                data = tomli.load(f)
        except Exception:
            log_error_and_die("cannot read config file", exc_info=True)
        for key in data.keys():
            if key not in ("general", "context"):
                log_error_and_die(f"invalid section: {key} found in config file")
        try:
            config = Config.from_dict(data.get("general", {}))
        except (dataclasses_json.undefined.UndefinedParameterError, ValueError) as e:
            log_error_and_die(f"invalid general section in the config file: {e}")
        config.context_configs = data.get("context", {})
        for name, section in config.context_configs.items():
            if name not in CONTEXT_SOURCES:
                log_error_and_die(
                    f"invalid section: context.{name} found in config file"
                )
            try:
                if name in CONTEXT_CONFIGS:
                    CONTEXT_CONFIGS[name].from_dict(section)
            except dataclasses_json.undefined.UndefinedParameterError as e:
                log_error_and_die(
                    f"invalid context.{name} section in the config file: {e}"
                )
        return config


def dump(name: str, obj):
    print(f"<{name} dump>", file=sys.stderr)
    if rprint is not None:
        rprint(obj, file=sys.stderr)
    else:
        print(
            json.dumps(
                obj, indent=4, sort_keys=True, default=lambda o: "<not serializable>"
            ),
            file=sys.stderr,
        )
    print(f"</{name} dump>", file=sys.stderr)
