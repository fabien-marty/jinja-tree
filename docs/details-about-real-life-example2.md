# Getting a reference TOML configuration file rendered with default values read from code

> [!TIP]
> Read [this first example](details-about-real-life-example1.md) first.

## How it works

This use case is a little more complicated. We have to maintain [this file: `jinja-tree.toml`](jinja-tree.toml) as a reference default configuration file but
we don't want to duplicate default values from the code in this file (DRY principle).

Like with [the first example](details-about-real-life-example1.md), we use `jinja-tree` to render the [`jinja-tree.toml`](jinja-tree.toml) file from a [`jinja-tree.toml.template`](jinja-tree.toml.template) file.

But this time, the context variables are default values read from the code: no configuration file or environment variable can provide them. So `make doc` runs a small Python script, [`tools/make_doc.py`](../tools/make_doc.py), which adds them to the context before processing the tree like the CLI does:

```python
from jinja_tree.infra.config import Config
from jinja_tree.infra.controllers.cli_tree import process_tree
from jinja_tree.infra.utils import read_config_file_or_die

config = read_config_file_or_die(".jinja-tree.toml")
process_tree(
    config,
    extra_context={
        "default_config": Config(),  # the default configuration, as a variable
        # ...
    },
)
```

> [!TIP]
> If you don't need to write the rendered files next to their templates, use the
> [Python library](../README.md#python-library) instead: `Renderer.render_tree()` returns
> the rendered files and writes nothing.

Now in the `jinja-tree.toml.template` file, we can use these context variables. For examples:

```toml
# Replace target files if they already exist (if true)
replace = {{ default_config.replace|lower }}
```

to get: `replace = true` in the target file.

More complex example:

```toml
# Dirname patterns to ignore recursively (fnmatch patterns to match against dirname only)
ignore_dirnames = [{{ default_config.ignore_dirnames|map('double_quotes')|join(', ') }}]
```

to get: `ignore_dirnames = ["venv", "site-packages", "__pypackages__", "node_modules", "__pycache__", ".*"]` in the target file.

Of course, you can also use loops:

```toml
# Disable embedded jinja extensions (if true)
# List of embedded jinja extensions (for information only):
{% for x in embedded_jinja_extensions -%}
# - {{x}}
{% endfor -%}
```

to get:

```toml
# Disable embedded jinja extensions (if true)
# List of embedded jinja extensions (for information only):
# - jinja_tree.app.embedded_extensions.counter.CounterExtension
# - jinja_tree.app.embedded_extensions.from_json.FromJsonExtension
# - jinja_tree.app.embedded_extensions.from_toml.FromTomlExtension
# - jinja_tree.app.embedded_extensions.shell.ShellExtension
# - jinja_tree.app.embedded_extensions.fnmatch.FnMatchExtension
# - jinja_tree.app.embedded_extensions.double_quotes.DoubleQuotesExtension
# - jinja_tree.app.embedded_extensions.urlencode.UrlEncodeExtension
```

Go back to [main README](../README.md) file.
