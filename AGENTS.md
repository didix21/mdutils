# mdutils

A Python package for creating Markdown files from Python code.

## Scope and Audience

These instructions apply to every agent working on mdutils, including in forks.
Sections marked maintainer-only apply only when the acting GitHub account has
write access to the canonical `didix21/mdutils` repository. If you can't verify
that, skip them.

## Project Layout

- `mdutils/mdutils.py`: `MdUtils`, the main class that builds a document.
- `mdutils/tools/`: one module per Markdown element (`Header`, `Table`, `Link`,
  `Image`, `Html`, `MDList`, `TableOfContents`, `TextUtils`).
- `mdutils/fileutils/`: reading and writing Markdown files (`MarkDownFile`).
- `mdutils/_shared/`: private helpers shared by modules, such as anchors and
  references. Not part of the public API.
- `mdutils/__init__.py`: the public API. Anything re-exported here is public.
- `tests/`: pytest tests, mirroring the package layout (`tests/test_tools/`,
  `tests/test_fileutils/`, ...).
- `doc/source/`: Sphinx docs published on Read the Docs, and the examples in
  `doc/source/examples/`.
- `skills/mdutils/`: the agent skill for people who use mdutils in their projects,
  installed with `npx skills add didix21/mdutils`. Not for work on this repository.
- `scripts/update-release.py`: version bump used by the release workflow.

## Principles

- **Backwards compatibility matters.** mdutils is a stable library used by
  others. Don't change the output of existing methods, or rename or remove public
  names, without an issue that agrees on it. Deprecate first with a
  `DeprecationWarning`, and remove in a major version.
- **Elements render text, `MdUtils` composes them.** Logic for one Markdown
  element belongs in its own module under `mdutils/tools/` and returns strings.
  `MdUtils` should stay a thin layer that calls those tools; don't grow it with
  element-specific logic.
- **Output is plain, valid Markdown.** Prefer standard Markdown syntax that
  renders the same on GitHub and other common renderers. HTML is only for what
  Markdown can't express (`Html.image` size and alignment, text color).
- **No runtime dependencies.** The package depends only on the standard library.
  Don't add one without an issue that agrees on it.
- **Typed public API.** The package ships `py.typed`. New and changed code needs
  type hints that pass `mypy`.

## Testing

Install the dev tools with `pip install --group dev` (pip 25.1 or later), then
run the same checks as CI before committing:

```bash
ruff check
ruff format --check
mypy
pytest --doctest-modules mdutils tests
```

- ruff, mypy and pytest are configured in `pyproject.toml`. The line limit is
  120 characters. Run `ruff format` to format the code.
- mypy is strict for `mdutils.elements` and `mdutils._shared`: new code there
  needs complete type hints.
- Doctests run in CI, so examples in docstrings must produce exactly the output
  they show.
- Every bug fix needs a test that fails without the fix. Every new feature needs
  tests for its output, including edge cases such as empty input and characters
  that need escaping.
- Tests also run on Windows. Don't hardcode `/` paths or `\n` vs `\r\n`
  assumptions about files written to disk.

Don't bypass a failing check. Fix it, or explain exactly why it is unrelated.

## Docs

- `README.md` is partly generated: everything from the
  `mdutils.elements Example` heading to the end is replaced by
  `doc/source/examples/Example_Elements.md`, with the paths of its images changed,
  when `doc/copy-md-example-to-readme.py` runs. Edit content above that heading
  directly; edit the example below it through `doc/source/examples/`.
- When a user-facing change needs docs, update `doc/source/` and, if relevant,
  the examples, in the same PR.
- When the public API changes, update `skills/mdutils/` too. Keep it short: it links
  to the guide for the details.
- Write docstrings for public classes and methods, with an example when it
  helps.

## Changelog and Versions

Don't edit the version number (`pyproject.toml`) or `CHANGELOG.md` by hand. The release workflow updates them from the merged PRs and their labels.

## Branches, Commits and Pull Requests

Follow `CONTRIBUTING.md`. In short:

- Discuss the change in an issue first. Every PR references an issue.
- Branch from `master` and name it `<prefix>/GH-<issue>-<slug>`, for example
  `fix/GH-120-bullet-markers`. The prefix sets the PR label and the release notes
  section: `feature/` or `feat/`, `fix/` or `bug/`, `chore/`, `ci/` or
  `maintenance/`.
- Use lowercase [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
  in the imperative mood, without a trailing period:
  `fix(lists): require whitespace after list markers`.
- End the commit body with `Closes #<issue>`.
- A PR contains a single squashed commit, and its title is the commit subject.
- Mark breaking changes with `!` and a `BREAKING CHANGE:` footer. The `!` in the
  PR title adds the `breakingchange` label; check that the PR has it.
- Before committing, propose the commit message and get alignment.
- Never merge a pull request. A maintainer does the final merge.

## Code Conventions

- Python 3 with type hints. Keep compatibility with the Python versions declared
  in `pyproject.toml`.
- Follow PEP 8 for new code. Existing module names such as `Header.py` stay as
  they are until they are renamed in a planned breaking change.
- Use `warnings.warn` for problems the user should know about but that don't stop
  the document from being written, such as unfilled markers.
- Keep functions small and side-effect free where possible: tools return
  strings, and only `MdUtils` and `fileutils` write files.

## Releases (maintainer-only)

Releases are automated and described in `CONTRIBUTING.md`. Don't run the
**Prepare release** or **Publish release to PyPI** workflows, publish a release,
or push tags unless a maintainer explicitly asks you to. Publishing to PyPI
can't be undone.

## Opening Issues and PRs

Before opening an issue or a PR, search open and closed issues for duplicates
and use the matching issue template. Keep issues short: the problem, the
proposal and the acceptance criteria. For bugs, include the mdutils and Python
versions and the shortest code that reproduces the problem, with the actual and
the expected output.
