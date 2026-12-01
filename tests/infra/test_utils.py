import os

import pytest

from jinja_tree.infra.utils import get_config_file_path, read_config_file_or_die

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


def test_read_config_file(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text(
        '[general]\ncontext_sources = ["config", "toml"]\n'
        '[context.config]\nfoo = "bar"\n'
        "[context.toml]\npaths = []\n"
    )

    config = read_config_file_or_die(str(path))

    assert config.load_context() == {"foo": "bar"}


@pytest.mark.parametrize(
    "content",
    [
        "[action.extension]\n",
        "[general]\nchange_cwd = true\n",
        '[general]\ncontext_sources = ["plugin"]\n',
        "[context.custom]\n",
        "[context.dotenv]\nfoo = 1\n",
    ],
)
def test_read_config_file_rejects_invalid_content(tmp_path, content):
    path = tmp_path / "config.toml"
    path.write_text(content)

    with pytest.raises(SystemExit):
        read_config_file_or_die(str(path))
