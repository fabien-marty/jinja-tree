import os

import pytest

from jinja_tree.infra.utils import get_config_file_path

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")


@pytest.fixture
def dir2_cwd_fixture():
    old_cwd = os.getcwd()
    os.chdir(os.path.join(DATA_DIR, "dir1", "dir2"))
    yield old_cwd
    os.chdir(old_cwd)


def test_get_config_file_path(dir2_cwd_fixture):
    path = get_config_file_path()
    assert path == os.path.join(DATA_DIR, "dir1", ".jinja-tree.toml")
    path = get_config_file_path(cli_option="foo")
    assert path == "foo"
    path = get_config_file_path(cwd=os.path.join(SCRIPT_DIR, "..", "..", ".."))
    assert path is None

