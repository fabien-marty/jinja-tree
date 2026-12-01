# AGENTS.md

This document provides essential context and guidelines for AI agents working on the jinja-tree repository.

## Overview

`jinja-tree` is a Python CLI that renders Jinja templates across a directory tree.

The default workflow is:

- walk a root directory recursively
- identify template files by their suffix (by default, files ending with `.template`)
- build a rendering context from the configured context sources (TOML files, config file values, environment variables, dotenv file)
- render each matching file through Jinja2
- write the rendered result to the target path (the template path without its suffix), optionally deleting the template

The CLI is a thin layer over a Python library (`import jinja_tree`), which renders without writing anything. The repository also ships a second CLI, `jinja-stdin`, which renders a single template received on standard input using the same configuration.

The codebase is organized around a library layer (`jinja_tree/app`, which must not import the CLI stack: typer, rich, stlog, dataclasses-json) and a CLI layer (`jinja_tree/infra`) containing the configuration and the CLI entrypoints.

### Key libraries

- `jinja2`: template engine used for rendering files and stdin input, including support for custom extensions, includes, and inheritance
- `typer`: CLI framework used by `jinja-tree` and `jinja-stdin`
- `stlog`: structured logging used across the application
- `dataclasses-json`: parsing and validation of the CLI configuration
- `tomli`: TOML parsing for configuration and TOML-backed context input
- `python-dotenv`: loading context values from dotenv files
- `pytest`: test runner
- `ruff`: formatting and linting
- `ty`: static type checking

## Directives

### Execute linting systematically (style, type checking...)

- After each change, execute `make lint || echo "FAILED"` to execute all these linting tools. This execution can autofix some issues.
- If the last line of the output is "FAILED", fix the issues and re-run the linting until it succeeds.

### Execute tests

- After each python code change, execute `make test || echo "FAILED"` to execute all unit tests.
- If the last line of the output is "FAILED", fix the issues and re-run the tests until it succeeds.
- You can execute a specific test file with `uv run pytest tests/common/source_config/test_service.py` for example.

### Makefile targets

- `make sync` — Sync dependencies with uv
- `make lint` — Run all linters (ruff check + format, ty check, import-linter)
- `make test` — Run all tests
- `make clean` — Clean build artifacts

## Architecture

High-level flow:

- `Renderer` in `jinja_tree/app/renderer.py` lists the templates of a tree (`iter_templates`) and renders them (`render_tree`, `render_file`, `render_string`) with a single Jinja environment, adding the built-in `JINJA_*` variables to the given context
- `default_environment` in the same module builds the default Jinja environment: strict undefined, embedded extensions, `./` / `../` template names relative to the including template
- `jinja_tree/app/context.py` loads context from TOML files, dotenv files and environment variables
- `Config` in `jinja_tree/infra/config.py` holds the CLI configuration and builds the renderer and the context from it
- `process_tree` in `jinja_tree/infra/controllers/cli_tree.py` renders the tree and writes the targets
- CLI controllers in `jinja_tree/infra/controllers/` parse options and load the configuration file

Important built-in behavior:

- embedded Jinja extensions are enabled by default from `jinja_tree/app/embedded_extensions/`
- files ending in `.template` are processed by default
- directories such as `venv`, `node_modules`, `__pycache__`, and hidden directories are ignored by default
- a `.jinja-tree-ignore` file causes the matching directory subtree to be skipped entirely
- rendering never changes the working directory; the `shell` filter runs commands from the template's directory
- `make doc` renders this repository's documentation with `tools/make_doc.py`
