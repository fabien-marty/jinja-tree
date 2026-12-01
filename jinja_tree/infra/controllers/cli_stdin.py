import sys

import typer
import typer.core

from jinja_tree.infra.controllers.cli_common import (
    ConfigFileType,
    ContextSourcesType,
    DisableEmbeddedExtensionsType,
    ExtensionType,
    ExtraSearchPathsType,
    LogLevelType,
    StrictUndefinedType,
    VerboseType,
    get_config,
)
from jinja_tree.infra.utils import dump, setup_logger

# disable rich usage in typer
typer.core.rich = None  # type: ignore
app = typer.Typer(add_completion=False)


@app.command()
def pipe(
    config_file: ConfigFileType = None,
    log_level: LogLevelType = "INFO",
    verbose: VerboseType = False,
    extra_search_path: ExtraSearchPathsType = None,
    jinja_extension: ExtensionType = None,
    context_source: ContextSourcesType = None,
    strict_undefined: StrictUndefinedType = None,
    disable_embedded_jinja_extensions: DisableEmbeddedExtensionsType = None,
):
    """
    Process the standard input with Jinja templating system and return the result on the standard output.

    """
    config = get_config(
        config_file_path=config_file,
        extra_search_path=extra_search_path,
        context_sources=context_source,
        jinja_extension=jinja_extension,
        strict_undefined=strict_undefined,
        disable_embedded_jinja_extensions=disable_embedded_jinja_extensions,
        log_level=log_level,
        verbose=verbose,
    )
    setup_logger(config.log_level)
    context = config.load_context()
    if config.verbose:
        dump("config", config)
        dump("context", context)
    print(config.make_renderer().render_string(sys.stdin.read(), context))


if __name__ == "__main__":
    app()
