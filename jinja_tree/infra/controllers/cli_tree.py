import typer
import typer.core

from jinja_tree.app import dump
from jinja_tree.app.context import ContextService
from jinja_tree.app.jinja import JinjaService
from jinja_tree.app.jinja_tree import JinjaTreeService
from jinja_tree.infra.controllers.cli_common import (
    BlankRunType,
    ConfigFileType,
    ContextPluginsType,
    DisableEmbeddedExtensionsType,
    ExtensionType,
    ExtraSearchPathsType,
    LogLevelType,
    RootDirType,
    StrictUndefinedType,
    VerboseType,
    get_config,
)
from jinja_tree.infra.utils import (
    make_context_adapters_from_config,
    setup_logger,
)

logger = stlog.getLogger("jinja-tree")


# disable rich usage in typer
typer.core.rich = None  # type: ignore
app = typer.Typer(add_completion=False)


def get_source_content(source_absolute_path: str) -> str:
    with open(source_absolute_path) as f:
        return f.read()


def get_target_content(target_absolute_path: str) -> str:
    with open(target_absolute_path) as f:
        return f.read()


def set_target_content(
    target_absolute_path: str,
    content: str,
    source_absolute_path: str,
    blank_run: bool = False,
):
    if (
        os.path.isfile(target_absolute_path)
        and get_target_content(target_absolute_path) == content
    ):
        logger.debug("No change to apply to the target file", path=target_absolute_path)
        return
    if blank_run:
        print(
            f"[BLANK RUN] Fake setting new content for {target_absolute_path}",
            file=sys.stderr,
        )
        print("[BLANK RUN]<new_content>", file=sys.stderr)
        print(content)
        print("[BLANK RUN]</new_content>", file=sys.stderr)
        return
    logger.info(
        "New content written to target file",
        path=target_absolute_path,
        source_path=source_absolute_path,
    )
    with open(target_absolute_path, "w") as f:
        f.write(content)


def delete_source_file(filepath: str, blank_run: bool = False):
    if blank_run:
        print(f"[BLANK RUN] Fake deleting {filepath}...", file=sys.stderr)
    else:
        logger.info("Deleting a file", path=filepath)
        os.unlink(filepath)


class JinjaTreeService:
    """
    A service class for processing tree of files using Jinja templates.

    Args:
        config: The configuration object.
        action_service: The Action service.
        jinja_service: The JinjaService object to render single strings.
        blank_run: Flag indicating if it is a blank run.
    """

    def __init__(
        self,
        config: Config,
        action_service: ActionService,
        jinja_service: JinjaService,
        blank_run: bool = False,
    ):
        self.config = config
        self.action_service = action_service
        self.jinja_service = jinja_service
        self.blank_run = blank_run

    def trace(self, msg: str, **kwargs):
        if self.config.verbose:
            logger.debug(msg, **kwargs)

    def do_process_action(self, action: ProcessFileAction):
        content = get_source_content(action.source_absolute_path)
        logger.debug(
            "Processing a file",
            path=action.source_absolute_path,
            target=action.target_absolute_path,
        )
        result = self.jinja_service.render_string(content, action.source_absolute_path)
        set_target_content(
            action.target_absolute_path,
            result,
            action.source_absolute_path,
            blank_run=self.blank_run,
        )
        if action.delete_original:
            delete_source_file(action.source_absolute_path, blank_run=self.blank_run)


@app.command()
def tree(
    root_dir: RootDirType,
    config_file: ConfigFileType = None,
    log_level: LogLevelType = "INFO",
    verbose: VerboseType = False,
    extra_search_path: ExtraSearchPathsType = None,
    jinja_extension: ExtensionType = None,
    context_plugin: ContextPluginsType = None,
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
        context_plugins=context_plugin,
        disable_embedded_jinja_extensions=disable_embedded_jinja_extensions,
        root_dir=root_dir,
        log_level=log_level,
        verbose=verbose,
    )
    if config.verbose:
        dump("config", config)
    setup_logger(config.log_level)
    context_adapters = make_context_adapters_from_config(config)
    context_service = ContextService(config=config, adapters=context_adapters)
    jinja_service = JinjaService(config=config, context_service=context_service)
    jinja_tree_service = JinjaTreeService(
        config=config,
        jinja_service=jinja_service,
        blank_run=blank_run,
    )
    jinja_tree_service.process()


if __name__ == "__main__":
    app()
