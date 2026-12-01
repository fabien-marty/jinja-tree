import os

import pytest
from typer.testing import CliRunner

from jinja_tree.infra.controllers.cli_stdin import app as app_stdin
from jinja_tree.infra.controllers.cli_tree import app as app_tree

runner = CliRunner()


@pytest.fixture()
def fake_env():
    os.environ["JINJA_TREE_FOO"] = "BAR"
    yield
    os.environ.pop("JINJA_TREE_FOO")


def test_stdin(fake_env):
    result = runner.invoke(app_stdin, [], input="FOO{{JINJA_TREE_FOO}}")
    assert result.exit_code == 0
    assert result.stdout == "FOOBAR\n"


def write_config(tmp_path, general=""):
    path = tmp_path / "config.toml"
    path.write_text(f'[general]\n{general}\n[context.config]\nname = "world"\n')
    return str(path)


def test_tree_writes_targets_next_to_templates(tmp_path):
    root = tmp_path / "root"
    (root / "sub").mkdir(parents=True)
    (root / "sub" / "a.txt.template").write_text("Hello {{ name }}")

    result = runner.invoke(
        app_tree, ["--config-file", write_config(tmp_path), str(root)]
    )

    assert result.exit_code == 0, result.output
    assert (root / "sub" / "a.txt").read_text() == "Hello world"
    assert (root / "sub" / "a.txt.template").exists()


def test_tree_delete_original(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt.template").write_text("Hello {{ name }}")

    result = runner.invoke(
        app_tree,
        ["--config-file", write_config(tmp_path, "delete_original = true"), str(root)],
    )

    assert result.exit_code == 0, result.output
    assert (root / "a.txt").read_text() == "Hello world"
    assert not (root / "a.txt.template").exists()


def test_tree_replace_false_keeps_existing_targets(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt.template").write_text("Hello {{ name }}")
    (root / "a.txt").write_text("existing")

    result = runner.invoke(
        app_tree,
        ["--config-file", write_config(tmp_path, "replace = false"), str(root)],
    )

    assert result.exit_code == 0, result.output
    assert (root / "a.txt").read_text() == "existing"


def test_tree_blank_run_writes_nothing(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt.template").write_text("Hello {{ name }}")

    result = runner.invoke(
        app_tree,
        ["--blank-run", "--config-file", write_config(tmp_path), str(root)],
    )

    assert result.exit_code == 0, result.output
    assert "Hello world" in result.stdout
    assert not (root / "a.txt").exists()
