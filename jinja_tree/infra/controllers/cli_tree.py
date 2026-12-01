import os
import sys
from collections.abc import Mapping
from typing import Any

import stlog
import typer
import typer.core
from jinja2 import UndefinedError

from jinja_tree.infra.config import Config
from jinja_tree.infra.controllers.cli_common import (
    BlankRunType,
    ConfigFileType,
    ContextSourcesType,
    DisableEmbeddedExtensionsType,
    ExtensionType,
    ExtraSearchPathsType,
    LogLevelType,
    RootDirType,
    StrictUndefinedType,
    VerboseType,
    get_config,
)
from jinja_tree.infra.utils import dump, setup_logger

logger = stlog.getLogger("jinja-tree")

# disable rich usage in typer
typer.core.rich = None  # type: ignore
app = typer.Typer(add_completion=False)


def process_tree(
    config: Config,
    *,
    extra_context: Mapping[str, Any] | None = None,
    blank_run: bool = False,
) -> None:
    """Render the templates of the tree and write the results next to them.

    This is the library's `Renderer.render_tree`, plus the writing: targets that are
    directories (or existing files when `replace` is false) are skipped before
    rendering, and the templates are deleted afterwards if `delete_original` is set.
    """
    renderer = config.make_renderer()
    context = {**config.load_context(), **(extra_context or {})}
    if config.verbose:
        dump("config", config)
        dump("context", context)
    for source, target in renderer.iter_templates(
        suffixes=config.suffixes,
        ignore_filenames=config.ignore_filenames,
        ignore_dirnames=config.ignore_dirnames,
    ):
        source_path = os.path.join(renderer.root, source)
        target_path = os.path.join(renderer.root, target)
        if os.path.exists(target_path) and not os.path.isfile(target_path):
            logger.warning(f"target file: {target_path} is not a file => ignoring")
            continue
        if os.path.exists(target_path) and not config.replace:
            logger.warning(
                f"target file: {target_path} already exists and replace config parameter is False => ignoring"
            )
            continue
        logger.debug("Processing a file", path=source_path, target=target_path)
        try:
            content = renderer.render_file(source, context)
        except UndefinedError:
            logger.error(
                "error during the template rendering because of undefined variables (you can use the --no-strict-undefined flag to disable this)",
                path=source_path,
            )
            raise
        except Exception:
            logger.error(
                "An error occurred while processing the file", path=source_path
            )
            raise
        write_target(target_path, content, source_path, blank_run=blank_run)
        if config.delete_original:
            delete_source(source_path, blank_run=blank_run)


def write_target(
    target_path: str, content: str, source_path: str, blank_run: bool = False
):
    if os.path.isfile(target_path):
        with open(target_path) as f:
            if f.read() == content:
                logger.debug("No change to apply to the target file", path=target_path)
                return
    if blank_run:
        print(
            f"[BLANK RUN] Fake setting new content for {target_path}", file=sys.stderr
        )
        print("[BLANK RUN]<new_content>", file=sys.stderr)
        print(content)
        print("[BLANK RUN]</new_content>", file=sys.stderr)
        return
    logger.info(
        "New content written to target file", path=target_path, source_path=source_path
    )
    with open(target_path, "w") as f:
        f.write(content)


def delete_source(path: str, blank_run: bool = False):
    if blank_run:
        print(f"[BLANK RUN] Fake deleting {path}...", file=sys.stderr)
        return
    logger.info("Deleting a file", path=path)
    os.unlink(path)


@app.command()
def tree(
    root_dir: RootDirType,
    config_file: ConfigFileType = None,
    log_level: LogLevelType = "INFO",
    verbose: VerboseType = False,
    extra_search_path: ExtraSearchPathsType = None,
    jinja_extension: ExtensionType = None,
    context_source: ContextSourcesType = None,
    strict_undefined: StrictUndefinedType = None,
    blank_run: BlankRunType = False,
    disable_embedded_jinja_extensions: DisableEmbeddedExtensionsType = None,
):
    """
    Process a directory tree with the Jinja / Jinja2 templating system.

    """
    config = get_config(
        config_file_path=config_file,
        extra_search_path=extra_search_path,
        jinja_extension=jinja_extension,
        strict_undefined=strict_undefined,
        context_sources=context_source,
        disable_embedded_jinja_extensions=disable_embedded_jinja_extensions,
        root_dir=root_dir,
        log_level=log_level,
        verbose=verbose,
    )
    setup_logger(config.log_level)
    process_tree(config, blank_run=blank_run)


if __name__ == "__main__":
    app()
