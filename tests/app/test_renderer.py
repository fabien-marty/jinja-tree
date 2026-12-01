import os
import subprocess
import sys
from pathlib import Path

import jinja2
import pytest
from jinja2 import UndefinedError
from jinja2.ext import Extension

from jinja_tree import RenderedFile, Renderer, default_environment


def write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    root = tmp_path / "root"
    write(root / "README.md.template", "Hello {{ name }}")
    write(root / "sub" / "conf.yml.template", "{% include 'part.txt' %}")
    write(root / "sub" / "untouched.txt", "not a template")
    write(root / "part.txt", "part for {{ name }}")
    write(root / ".hidden.template", "hidden")
    write(root / "node_modules" / "x.template", "ignored")
    write(root / "skipped" / ".jinja-tree-ignore", "")
    write(root / "skipped" / "y.template", "ignored")
    return root


def test_render_tree_renders_templates_without_touching_the_tree(tree):
    before = sorted(tree.rglob("*"))

    result = list(Renderer(tree).render_tree({"name": "world"}))

    assert result == [
        RenderedFile("README.md.template", "README.md", "Hello world"),
        RenderedFile("sub/conf.yml.template", "sub/conf.yml", "part for world"),
    ]
    assert sorted(tree.rglob("*")) == before


def test_ignore_rules_can_be_overridden(tree):
    result = Renderer(tree).render_tree(
        {"name": "x"}, ignore_filenames=[], ignore_dirnames=["sub"]
    )

    assert [x.target for x in result] == [".hidden", "README.md", "node_modules/x"]


def test_root_is_not_matched_against_ignored_dirnames(tmp_path):
    root = write(tmp_path / "node_modules" / "a.template", "a").parent

    assert [x.target for x in Renderer(root).render_tree({})] == ["a"]


def test_the_longest_matching_suffix_is_removed(tmp_path):
    write(tmp_path / "a.txt.j2", "{{ 1 + 1 }}")
    write(tmp_path / "b.txt.template.j2", "{{ 2 + 2 }}")
    write(tmp_path / "c.txt.template", "{{ 3 + 3 }}")
    write(tmp_path / ".j2", "not a template")

    result = Renderer(tmp_path).render_tree(
        {}, suffixes=[".j2", ".template.j2"], ignore_filenames=[]
    )

    assert [(x.target, x.content) for x in result] == [("a.txt", "2"), ("b.txt", "4")]


def test_includes_are_searched_in_root_then_in_the_environment_loader(tmp_path):
    root = tmp_path / "root"
    includes = tmp_path / "includes"
    write(root / "a.template", "{% include 'shared.txt' %}")
    write(root / "shared.txt", "from root")
    write(includes / "shared.txt", "from includes")
    write(includes / "only.txt", "only in includes")
    write(root / "b.template", "{% include 'only.txt' %}")

    renderer = Renderer(root, default_environment(search_paths=[includes]))

    assert renderer.render_file("a.template", {}) == "from root"
    assert renderer.render_file("b.template", {}) == "only in includes"


def test_relative_includes(tmp_path):
    write(tmp_path / "a" / "b" / "c.template", "{% include './d.txt' %}")
    write(
        tmp_path / "a" / "b" / "d.txt", "{% include '../e.txt' %} {% include 'f.txt' %}"
    )
    write(tmp_path / "a" / "e.txt", "e")
    write(tmp_path / "f.txt", "f")

    assert Renderer(tmp_path).render_file("a/b/c.template", {}) == "e f"


def test_templates_are_compiled_once_and_reused_across_contexts(tree, monkeypatch):
    renderer = Renderer(tree)
    first = {x.target: x.content for x in renderer.render_tree({"name": "a"})}
    compiled = []
    monkeypatch.setattr(
        jinja2.Environment,
        "_compile",
        lambda self, source, filename: compiled.append(filename),
    )

    second = {x.target: x.content for x in renderer.render_tree({"name": "b"})}

    assert first["sub/conf.yml"] == "part for a"
    assert second["sub/conf.yml"] == "part for b"
    assert compiled == []


def test_context_does_not_leak_between_renders(tree):
    renderer = Renderer(tree)
    assert renderer.render_file("README.md.template", {"name": "a"}) == "Hello a"

    with pytest.raises(UndefinedError):
        renderer.render_file("README.md.template", {})


def test_the_environment_is_the_one_given(tree):
    environment = default_environment(undefined=jinja2.Undefined)
    renderer = Renderer(tree, environment)

    assert renderer.environment is environment
    assert renderer.render_file("README.md.template", {}) == "Hello "


def test_any_jinja_environment_can_be_used(tree):
    renderer = Renderer(tree, jinja2.Environment())

    assert renderer.render_file("README.md.template", {"name": "x"}) == "Hello x"


def test_builtin_variables(tmp_path):
    write(
        tmp_path / "sub" / "a.sh.template",
        "{{ JINJA_TREE_STYLE2_GENERATED_COMMENT }}\n"
        "{{ JINJA_TREE_RELATIVE_FILEPATH }} {{ JINJA_TREE_ROOT_DIR }}",
    )
    renderer = Renderer(
        tmp_path, generated_comment=("GENERATED", "from {{ relative_filepath }}")
    )

    result = renderer.render_file("sub/a.sh.template", {})

    assert (
        result == f"# GENERATED\n# from sub/a.sh.template\nsub/a.sh.template {tmp_path}"
    )


def test_render_string(tmp_path):
    write(tmp_path / "part.txt", "{{ x }}")

    result = Renderer(tmp_path).render_string("{% include 'part.txt' %}!", {"x": 1})

    assert result == "1!"


class ShoutExtension(Extension):
    def __init__(self, environment):
        super().__init__(environment)
        environment.filters["shout"] = lambda x: x.upper() + "!"


@pytest.mark.parametrize(
    "extension", [ShoutExtension, f"{__name__}.{ShoutExtension.__name__}"]
)
def test_extensions_as_class_or_dotted_path(tmp_path, extension):
    renderer = Renderer(tmp_path, default_environment(extensions=[extension]))

    assert renderer.render_string("{{ 'hi' | shout }}", {}) == "HI!"


def test_embedded_extensions_are_loaded_by_default_and_reset_per_render(tmp_path):
    write(tmp_path / "a.template", "{{ counter() }} {{ counter() }}")
    renderer = Renderer(tmp_path)

    assert renderer.render_file("a.template", {}) == "1 2"
    assert renderer.render_file("a.template", {}) == "1 2"
    with pytest.raises(UndefinedError):
        Renderer(tmp_path, default_environment(embedded_extensions=False)).render_file(
            "a.template", {}
        )


def test_shell_runs_in_the_directory_of_the_template(tmp_path):
    write(tmp_path / "sub" / "a.template", "{{ 'pwd' | shell }}")

    result = Renderer(tmp_path).render_file("sub/a.template", {})

    assert os.path.realpath(result.strip()) == os.path.realpath(tmp_path / "sub")


def test_rendering_does_not_change_the_working_directory(tree):
    cwd = os.getcwd()

    list(Renderer(tree).render_tree({"name": "x"}))

    assert os.getcwd() == cwd


def test_importing_the_library_does_not_import_the_cli_stack():
    code = (
        "import sys, jinja_tree; "
        "print(sorted({m.split('.')[0] for m in sys.modules} "
        "& {'typer', 'click', 'rich', 'stlog', 'dataclasses_json'}))"
    )

    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )

    assert result.stdout.strip() == "[]"
