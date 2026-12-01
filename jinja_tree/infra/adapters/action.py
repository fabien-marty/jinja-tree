import os
from typing import Any

import stlog

from jinja_tree.app.action import (
    ActionPort,
    BrowseDirectoryAction,
    DirectoryAction,
    FileAction,
    IgnoreDirectoryAction,
    IgnoreFileAction,
    ProcessFileAction,
)
from jinja_tree.app.config import Config
from jinja_tree.infra.utils import is_fnmatch_ignored

REPLACE_DEFAULT = True
DELETE_ORIGINAL_DEFAULT = False

logger = stlog.getLogger("jinja-tree")


class ExtensionsActionAdapter(ActionPort):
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

    def trace(self, msg: str, **kwargs):
        if self.config.verbose:
            logger.debug(msg, **kwargs)

