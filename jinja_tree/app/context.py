import datetime
import os
from typing import Any

from jinja2 import Template

from jinja_tree.app import dump
from jinja_tree.app.config import Config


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
