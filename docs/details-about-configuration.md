<!-- *** GENERATED FILE - DO NOT EDIT *** -->
<!-- To modify this file, edit docs/details-about-configuration.md.template and launch 'make doc' -->

# Details about configuration

You have two options to configure the `jinja-tree`:

- the first one is to provide configuration options with CLI options
- the second one is to provide a configuration file `.jinja-tree.toml` 

> [!IMPORTANT]
> CLI options have higher priority than configuration file.
>
> But there are only CLI options for some "general" configuration keys (not for context sources configuration). **So you have more options in the configuration file**

## CLI options

<details>

<summary>CLI options reference of the `jinja-tree` CLI</summary>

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

<details>

<summary>CLI options reference of the `jinja-stdin` bonus CLI</summary>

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

## Configuration file

### How the configuration file is found?

- if you set the `--config-file` CLI option, the configuration file is the one you set
- if the environment variable `JINJA_TREE_CONFIG_FILE` is set, the configuration file is the one set in this environment variable value
- otherwise, the configuration file is the first `.jinja-tree.toml` file found up from current working directory (we recursively search up from current working directory)

> [!TIP]
> The most common way to use the configuration file is to put it in the root directory of your project/repository. Its name must be `.jinja-tree.toml`.

### Reference (with all keys and default values)

<details>

<summary>Configuration file reference</summary>

[Full file example](jinja-tree.toml):

```toml
#############################
### General configuration ###
#############################
# (Note: all values here are the default values)

[general]

# Search paths to jinja, for includes (searched after the root directory)
extra_search_paths = []

# Crash when templates use undefined variables (if true)
strict_undefined = true

# Disable embedded jinja extensions (if true)
# List of embedded jinja extensions (for information only):
# - jinja_tree.app.embedded_extensions.counter.CounterExtension
# - jinja_tree.app.embedded_extensions.from_json.FromJsonExtension
# - jinja_tree.app.embedded_extensions.from_toml.FromTomlExtension
# - jinja_tree.app.embedded_extensions.shell.ShellExtension
# - jinja_tree.app.embedded_extensions.fnmatch.FnMatchExtension
# - jinja_tree.app.embedded_extensions.double_quotes.DoubleQuotesExtension
# - jinja_tree.app.embedded_extensions.urlencode.UrlEncodeExtension
disable_embedded_jinja_extensions = false

# Jinja extensions to add (full paths)
# Notes:
# - jinja-tree provides embedded extensions which will be added automatically to this list
# - you can disable embedded extensions with 'disable_embedded_jinja_extensions = true'
jinja_extensions = []

# Suffixes of the files to process (the longest matching one is removed to get the target file)
# Example: [".j2", ".jinja2", ".template"]
suffixes = [".template"]

# Filename patterns to ignore (fnmatch patterns to match against basename only)
ignore_filenames = [".*"]

# Dirname patterns to ignore recursively (fnmatch patterns to match against dirname only,
# the root directory itself is never ignored)
ignore_dirnames = ["venv", "site-packages", "__pypackages__", "node_modules", "__pycache__", ".*"]

# Replace target files if they already exist (if true)
replace = true

# Delete original (template) file after processing (if true)
delete_original = false

# Context sources, merged in this order (if two sources provide the same variable, the latest wins)
# Available sources: toml, config, env, dotenv (see the [context.<source>] sections below)
context_sources = ["toml", "config", "env", "dotenv"]

# Generated comment template: line1 for context
# Available placeholders: {{utcnow}}, {{absolute_path}}, {{dirname}}, {{basename}}, {{relative_filepath}}
context_generated_comment_line1 = "*** GENERATED FILE - DO NOT EDIT ***"

# Generated comment template: line2 for context
# Available placeholders: {{utcnow}}, {{absolute_path}}, {{dirname}}, {{basename}}, {{relative_filepath}}
context_generated_comment_line2 = "This file was generated by jinja-tree (https://github.com/fabien-marty/jinja-tree) from the template file: {{relative_filepath}}"


######################################
### Context sources configurations ###
######################################
[context.env]

# Fnmatch patterns (for environment variable names) to ignore
# Example: ["FOO*", "*BAR"]  for ignoring all env var starting with FOO or ending with BAR
ignores = []

[context.dotenv]

# dotenv file path (absolute or relative), if set to an empty string (""), dotenv support is disabled
path = ".env"

# Fnmatch patterns (for dotenv variable names) to ignore
# Example: ["FOO*", "*BAR"]  for ignoring all dotenv var starting with FOO or ending with BAR
ignores = []

[context.config]

# You can add key/values below, they will be available in Jinja2 context

# [...]

[context.toml]

# paths to the toml files to load as context (list of absolute or relative paths),
# deep-merged in this order (tables are merged, other values of later files win)
# If empty:
# - we will use the content of the JINJA_TREE_TOML_CONTEXT_PATHS env var (comma-separated) as paths
# - if empty, the toml context will not be available (but no error will be raised)
#
# If a file does not exist, or if it is not a valid toml file, an error will be raised.
paths = []
```

</details>

Go back to [main README](../README.md) file.