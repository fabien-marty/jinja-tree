<!-- *** GENERATED FILE - DO NOT EDIT *** -->
<!-- To modify this file, edit README.md.template and launch 'make doc' -->

# jinja-tree

![Python Badge](https://raw.githubusercontent.com/fabien-marty/common/refs/heads/main/badges/python312plus.svg)
[![UV Badge](https://raw.githubusercontent.com/fabien-marty/common/refs/heads/main/badges/uv.svg)](https://docs.astral.sh/uv/)
[![Mergify Badge](https://raw.githubusercontent.com/fabien-marty/common/refs/heads/main/badges/mergify.svg)](https://mergify.com/)
[![Renovate Badge](https://raw.githubusercontent.com/fabien-marty/common/refs/heads/main/badges/renovate.svg)](https://docs.renovatebot.com/)
[![MIT Licensed](https://raw.githubusercontent.com/fabien-marty/common/refs/heads/main/badges/mit.svg)](https://en.wikipedia.org/wiki/MIT_License)

## What is it?

`jinja-tree` is a CLI utility to process [jinja (jinja2)](https://jinja.palletsprojects.com/) templates
recursively in a directory tree.

It can also be used as a Python library, to render templates from your own code.

It recursively searches for files with a given suffix (`.template` by default) and processes them with the [Jinja (Jinja2)](https://jinja.palletsprojects.com/) templates engine, reading the context variables from:

- a configuration file
- TOML files
- environment variables
- dotenv files

Then, the processed content is written into another file with the same name/path but with the suffix removed. The original file can also be deleted (but this is not the default behavior).

<details>

<summary>Full example about overall operation</summary>

Let's imagine the following directory structure:

```
/foo/
/foo/README.md.template
/foo/bar/baz.py.template
/foo/bar/another.file
```

And execute `jinja-tree /foo` with the default configuration.

We get:

```
/foo/
/foo/README.md.template
/foo/README.md <= NEW FILE FROM README.md.template jinja2 processing
/foo/bar/baz.py.template
/foo/bar/baz.py <= NEW FILE FROM baz.py.template jinja2 processing 
/foo/bar/another.file
```

</details>

## What's it for?

Your imagination is your limit 😅 but it's very useful for maintaining DRY documentation (for example `your-cli --help` output automatically updated in a markdown file), configuration files with default values read in code, including common blocks in different files...

**So it's a great tool for maintaining repositories in general.**

> [!TIP]
> Do you cant real-life examples? You can find some details about how we use it in this repository for:
> 
> - [getting `jinja-tree --help` output automatically added (and updated) in this README](docs/details-about-real-life-example1.md)
> - [getting a reference TOML configuration file rendered with default values read from code](docs/details-about-real-life-example2.md)

## Features

#### 1️⃣ Usable as a Python library

The CLI is a thin layer over a [Python library](#python-library): if you need variables
computed by code, or to render templates without writing files, use it directly.

#### 2️⃣ Very configurable

`jinja-tree` is very configurable. You can configure global options via CLI options or a configuration file.

Context sources are configurable via the configuration file.

See [this specification documentation page](docs/details-about-configuration.md) for more details.

#### 3️⃣ Embedded extensions

`jinja-tree` includes some extensions to Jinja templates engine:

- [to execute some commands (and get the corresponding output)](jinja_tree/app/embedded_extensions/shell.py)
- [to parse JSON strings into Python objects)](jinja_tree/app/embedded_extensions/from_json.py)
- ..

<details>

<summary>Usage examples</summary>

#### `shell` extension


```jinja
{{ "date"|shell() }}
```

=> will render something like: `Sun Jan 28 15:11:44 CET 2024`


#### `from_json` extension


```bash
export MYENV='["foo", "bar", "baz"]'

(
    cat <<EOF
{% for item in MYENV|from_json() -%}
- {{ item }}
{% endfor %}
EOF
) | jinja-stdin
```


=> will render something like:

```
- foo
- bar
- bar
```

</details>

See [this directory](jinja_tree/app/embedded_extensions/) for others

#### 4️⃣ Full Jinja / Jinja2 support (including "includes" and "inheritance")

Templates are searched in the root directory first, then in the configured search paths.
So you can use Jinja "includes" and "inheritance" features.

A template name starting with `./` or `../` (for example `{% include "./header.md" %}`)
is relative to the including template.

> [!NOTE]
> The `shell` filter runs its commands from the directory of the rendered template.

## Installation

`pip install jinja-tree`

> [!TIP]
> If you want to get a better readability of `jinja-tree` output (colors...), you can also use `pip install rich` to install 
> this **optional** dependency.

## Usage

### Main CLI

```
jinja-tree .
```

> [!NOTE]
> The `.` in the previous command in the "root directory" (the directory `jinja-tree` will explore recursively to find files to process). You can replace it with any directory you want. By using `.`, you will process all files in the current directory and its subdirectories.

<details>

<summary>Main CLI options</summary>

```
                                                                                                                        
 Usage: jinja-tree [OPTIONS] ROOT_DIR                                                                                   
                                                                                                                        
 Process a directory tree with the Jinja / Jinja2 templating system.                                                    
                                                                                                                        
╭─ Arguments ──────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ *    root_dir      PATH  root directory [required]                                                                   │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ --config-file                                                               TEXT  config file path (default: first   │
│                                                                                   '.jinja-tree.toml' file found up   │
│                                                                                   from current working dir), can     │
│                                                                                   also be see with                   │
│                                                                                   JINJA_TREE_CONFIG_FILE env var     │
│                                                                                   [env var: JINJA_TREE_CONFIG_FILE]  │
│ --log-level                                                                 TEXT  log level (DEBUG, INFO, WARNING or │
│                                                                                   ERROR)                             │
│                                                                                   [default: INFO]                    │
│ --verbose                             --no-verbose                                increase verbosity of the DEBUG    │
│                                                                                   log level (note: this forces       │
│                                                                                   log-level = DEBUG)                 │
│                                                                                   [default: no-verbose]              │
│ --extra-search-path                                                         PATH  Search path to jinja (can be used  │
│                                                                                   multiple times)                    │
│ --jinja-extension                                                           TEXT  jinja extension to load            │
│ --context-source                                                            TEXT  context source: toml, config, env  │
│                                                                                   or dotenv (can be used multiple    │
│                                                                                   times, later sources win)          │
│ --strict-undefined                    --no-strict-undefined                       if set, raise an error if a        │
│                                                                                   variable does not exist in context │
│ --blank-run                           --no-blank-run                              if set, execute a blank run        │
│                                                                                   (without modifying or deleting     │
│                                                                                   anything)                          │
│                                                                                   [default: no-blank-run]            │
│ --disable-embedded-jinja-extensio…    --no-disable-embedded-jinja-exten…          disable embedded jinja extensions  │
│ --help                                                                            Show this message and exit.        │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯


``` 

</details>

### Bonus CLI (if you want to process only one file but with the same behavior)

```bash
cat /path/to/your/file/to/process | jinja-stdin >/path/to/your/processed/file
```

or (if you want to process only a string):


```console
$ export FOO=bar
$ echo "Hello {{FOO}}" | jinja-stdin
Hello bar
```


<details>

<summary>Bonus CLI options</summary>

```
                                                                                                                        
 Usage: jinja-stdin [OPTIONS]                                                                                           
                                                                                                                        
 Process the standard input with Jinja templating system and return the result on the standard output.                  
                                                                                                                        
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ --config-file                                                               TEXT  config file path (default: first   │
│                                                                                   '.jinja-tree.toml' file found up   │
│                                                                                   from current working dir), can     │
│                                                                                   also be see with                   │
│                                                                                   JINJA_TREE_CONFIG_FILE env var     │
│                                                                                   [env var: JINJA_TREE_CONFIG_FILE]  │
│ --log-level                                                                 TEXT  log level (DEBUG, INFO, WARNING or │
│                                                                                   ERROR)                             │
│                                                                                   [default: INFO]                    │
│ --verbose                             --no-verbose                                increase verbosity of the DEBUG    │
│                                                                                   log level (note: this forces       │
│                                                                                   log-level = DEBUG)                 │
│                                                                                   [default: no-verbose]              │
│ --extra-search-path                                                         PATH  Search path to jinja (can be used  │
│                                                                                   multiple times)                    │
│ --jinja-extension                                                           TEXT  jinja extension to load            │
│ --context-source                                                            TEXT  context source: toml, config, env  │
│                                                                                   or dotenv (can be used multiple    │
│                                                                                   times, later sources win)          │
│ --strict-undefined                    --no-strict-undefined                       if set, raise an error if a        │
│                                                                                   variable does not exist in context │
│ --disable-embedded-jinja-extensio…    --no-disable-embedded-jinja-exten…          disable embedded jinja extensions  │
│ --help                                                                            Show this message and exit.        │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯


``` 

</details>

### Python library

`jinja-tree` can also be used from Python code. Importing `jinja_tree` doesn't import the
CLI stack (`typer`, `rich`, `stlog`...).


```python
import jinja_tree

renderer = jinja_tree.Renderer(
    "templates/",
    jinja_tree.default_environment(search_paths=["shared/"]),
)
context = jinja_tree.load_toml_context(["defaults.toml", "project.toml"])

for rendered in renderer.render_tree(context):
    print(rendered.source, rendered.target, len(rendered.content))
```


- `Renderer(root, environment, generated_comment)` is a frozen dataclass. Templates are
  loaded from `root` first, then with the loader of `environment`, and compiled once:
  reuse a renderer to render its tree with several contexts.
- `environment` is any Jinja environment, used as given (`renderer.environment`).
  `default_environment(search_paths, extensions, embedded_extensions=True,
  undefined=StrictUndefined)` builds the one the CLI uses: undefined variables raise,
  the embedded extensions are loaded, and `./` / `../` template names are relative to the
  including template (`jinja_tree.Environment`).
- `render_tree(context, suffixes=..., ignore_filenames=..., ignore_dirnames=...)` only
  renders: it doesn't write, rename or delete anything, nor change the working directory.
  It yields `RenderedFile(source, target, content)` objects (paths relative to the root,
  with `/` separators), sorted by path. `iter_templates()` lists the same files without
  rendering them, `render_file(path, context)` renders one of them and
  `render_string(content, context)` renders a string.
- The context is passed to each call and never stored. The built-in variables
  (`JINJA_TREE_RELATIVE_FILEPATH`, `JINJA_TREE_STYLE1_GENERATED_COMMENT`...) are added
  over it.
- `load_toml_context(paths)`, `load_dotenv_context(path, ignores)` and
  `load_env_context(ignores)` read the context sources of the CLI; merge their results
  as you like (`deep_merge` merges nested tables).

The CLI does exactly this, then writes each rendered file next to its template.

## Upgrading from 0.x

This version removes the plugin system and the options that changed the working
directory. If you use them:

| Before | Now |
|---|---|
| `context_plugins` (`--context-plugin`), with the built-in classes | `context_sources` (`--context-source`): `toml`, `config`, `env`, `dotenv`. The `[context.<name>]` sections are unchanged. |
| A custom context plugin | Compute the variables in Python and use the library (or the CLI's `process_tree(config, extra_context=...)`), or write them to a TOML / dotenv file read by the CLI |
| `action_plugins`, custom action plugins, the rename action | Removed |
| `[action.extension]`: `extensions`, `filename_ignores`, `dirname_ignores`, `replace`, `delete_original` | `[general]`: `suffixes`, `ignore_filenames`, `ignore_dirnames`, `replace`, `delete_original` |
| `change_cwd` (rendering from each template's directory) | Removed: the working directory never changes. The `shell` filter runs its commands from the template's directory, and templates have `JINJA_TREE_DIRNAME` / `JINJA_TREE_ROOT_DIR` for the rest |
| `add_processed_file_dir_to_search_path` | Relative template names: `{% include "./file" %}` |
| `add_root_dir_to_search_path` | Removed: the root directory is always searched first |
| `add_cwd_to_search_path` | Removed (it had no effect) |
| `[context.toml]` `path` and the `JINJA_TREE_TOML_CONTEXT_PATH` env var | `paths` and `JINJA_TREE_TOML_CONTEXT_PATHS` |

Behaviour changes for the files that are processed:

- Files are processed sorted by path.
- When several suffixes match a file name, the longest one is removed (before: the last one in the list).
- The root directory is never ignored because of `ignore_dirnames` (before: its name was matched too).