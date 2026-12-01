import os
from dataclasses import dataclass, field
from typing import Any

import tomli
from dataclasses_json import DataClassJsonMixin, Undefined
from dotenv import dotenv_values

from jinja_tree.app.config import Config
from jinja_tree.app.context import ContextPort
from jinja_tree.infra.utils import is_fnmatch_ignored

