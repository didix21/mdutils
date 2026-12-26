# Contributing

When contributing to this repository, please first discuss the change you wish to make via issue, email, or any other method with the owners of this repository before making a change.

Please note we have a code of conduct, please follow it in all your interactions with the project.

## Branches

Create your branch from `master` and name it `<prefix>/GH-<issue>`, optionally followed by a short slug, for example `fix/GH-120-bullet-markers`.
The prefix sets the PR label automatically (see `.github/labeler.yml`), and that label decides where the change appears in the release notes and which part of the version is bumped:

| Branch prefix | PR label | Release notes section |
|---|---|---|
| `feature/`, `feat/` | `enhancement` | 🚀 Features |
| `fix/`, `bug/`, `bugfix/` | `bug` | 🐛 Bug Fixes |
| `chore/`, `ci/`, `maintenance/` | `maintenance` | 🧰 Maintenance |

Use `ci/` for CI changes, and `maintenance/` for documentation and other changes that don't affect the library's behavior.
If a PR introduces a breaking change, write `!` before the colon in its title, as in `feat(tables)!: ...`. That adds the `breakingchange` label, which makes the next release a major version. If you remove the `!` later, remove the label by hand.

### Maintenance branches

After a new major version is released, the previous one can still get patch releases, and minor releases if needed, from a maintenance branch named `release/v<major>`, for example `release/v1`.

- A maintainer creates the branch from the last release tag of that major version, only when it needs its first patch: `git switch -c release/v1 v1.9.1 && git push -u origin release/v1`. Create it only after the next major version is published, or its draft would mix with the draft of `master`. Protect it like `master`.
- If that tag is older than the workflows that support maintenance branches, cherry-pick that change onto the new branch first.
- Fix the bug on `master` first. Then cherry-pick the commit onto a branch created from the maintenance branch, such as `fix/GH-120-bullet-markers-v1`, and open a PR against the maintenance branch that references the same issue.
- A maintenance branch mostly gets bug fixes, security fixes and the CI changes needed to release them. Its version is bumped from the PR labels like on `master`, so a `feature/` PR makes the next release a minor version.

## Commit messages

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<optional scope>): <description>

<optional body>

Closes #<issue>
```

- Common types: `feat`, `fix`, `docs`, `test`, `refactor`, `ci`, `build`, `chore`.
- Write the description in the imperative mood and lowercase, without a trailing period.
- Mark breaking changes with `!` after the type or scope (`feat(tables)!: ...`) and a `BREAKING CHANGE:` footer.
- Use the same text as the commit subject for the PR title.

Examples:

```
fix(lists): require whitespace after list markers
ci: run PR labeler on ubuntu-latest with action v5
docs(contributing): document branch naming and Conventional Commits
```

## How to add an element

Elements are the classes in `mdutils/elements/`. To add one:

1. Write one subclass of `Block`, or of `Container` if it holds other blocks, in the file where it fits, such as `lists.py` for lists. Don't change `Document`, `core.py` or the render context.
2. Add it to `__all__` in `mdutils/elements/__init__.py`.
3. Add tests in `tests/test_elements/test_<file>.py`. Use the `to_html` fixture to check that the output renders as intended.
4. Write a Google-style docstring with a short `>>>` example. The tests run it.
5. Put Markdown rules that several elements need, such as anchors and escaping, in `mdutils/_shared/`, not in the element.
6. If the element needs data from the rest of the document, use a `StateKey` with `ctx.state()`, and `ctx.defer()` for output that needs the whole document. Never add a method to the render context.
7. Add an example to `doc/source/guide/elements.rst`, and a row to the elements in `skills/mdutils/SKILL.md`.

The [advanced examples](./doc/source/guide/advanced.rst) have an element of each kind.

Where it goes depends on which platforms support it:

- If several platforms have the idea, it goes in `mdutils.elements`, and `flavor` decides how it's written.
- If only one platform has it, and the others have no reasonable alternative, it goes in a module for that platform.

If it needs more than CommonMark, add it to the table in the "Outside GitHub" section of `doc/source/guide/elements.rst`.

## Documentation

The guide is in `doc/source/guide/`. The tests run every Python block in it, in the README and in the agent skill (`skills/mdutils/`). If a Markdown block follows one, it must be exactly what the Python block prints.

The scripts in `doc/source/examples/` have their output next to them, and the tests check that it's up to date. To update it, run them from that directory. `README.md` ends with the output of `Example_Elements.py`: update it by running `doc/copy-md-example-to-readme.py`.

To build the documentation:

```
pip install -r doc/requirements.txt
python -m sphinx -W -b html doc/source build/html
```

## Pull Request Process

1. Squash all your commits before opening the PR.
2. Ensure your pull request contains a single commit that references the issue it solves in a footer, for example `Closes #7`.
3. You may merge the Pull Request in once you have the sign-off of two other developers, or if you do not have permission to do that, you may request the second reviewer to merge it for you.

## Releasing a new version

Releases are automated with GitHub Actions, and only maintainers can make them. The versioning scheme we use is [SemVer](http://semver.org/).

Every push to `master` updates a draft release with the merged PRs. The PR labels decide its version: `breakingchange` bumps the major version, `enhancement` the minor version, and anything else the patch version.

Each [maintenance branch](#maintenance-branches) has its own draft, which only compares with the releases of its major version. To release a patch from one, follow the steps below on that branch instead of `master`.

**Don't change the version number or `CHANGELOG.md` by hand**, the workflow does it.

### 1. Check that `master` is ready

- The milestone has no open issues or PRs.
- The checks pass on the latest commit of `master`.
- For a major version, `README.md` no longer has the note that says it's in development.
- The draft in [Releases](https://github.com/didix21/mdutils/releases) has the expected version and lists all the merged PRs. If something is wrong, fix the PR labels and run the **Release Drafter** workflow again.

### 2. Prepare the release

Run the [Prepare release](https://github.com/didix21/mdutils/actions/workflows/prepare-release.yml) workflow on `master`, from the Actions tab or with:

```
gh workflow run prepare-release.yml --ref master
```

For a maintenance branch, use `--ref release/v1`.

It runs the tests, updates the version and `CHANGELOG.md`, builds the package, attaches it to the branch's draft release and pushes a `Bump version to vX.Y.Z` commit to the branch. On a maintenance branch, `CHANGELOG.md` only lists that branch's PRs and the tags of its major version.

From here until the release is published, **don't merge anything into that branch**. The tag is created from the branch when you publish, so it would include changes that aren't in the package.

### 3. Review the draft

- The `.whl` and `.tar.gz` files are attached and have the new version in their names.
- The release notes mention any change that users may notice, such as different output or new warnings. Edit them at this point, because each push to `master` regenerates the draft.

### 4. Publish

Edit the draft release, select **Set as the latest release** and publish it. For a release from a maintenance branch, leave **Set as the latest release** unselected, so the newest major version stays the latest release. This creates the tag and starts the [Publish release to PyPI](https://github.com/didix21/mdutils/actions/workflows/publish.yml) workflow, which uploads the attached files to [PyPI](https://pypi.org/project/mdutils/).

**This can't be undone**: PyPI doesn't allow uploading the same version twice.

If the upload fails, fix the cause and run the workflow again with the release tag:

```
gh workflow run publish.yml -f tag=vX.Y.Z
```

Finally, check that the new version is on PyPI and close the milestone.
