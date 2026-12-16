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
If a PR introduces a breaking change, add the `breakingchange` label by hand so the next release is a major version.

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

## Pull Request Process

1. Squash all your commits before opening the PR.
2. Ensure your pull request contains a single commit that references the issue it solves in a footer, for example `Closes #7`.
3. You may merge the Pull Request in once you have the sign-off of two other developers, or if you do not have permission to do that, you may request the second reviewer to merge it for you.

## Deployment

1. The versioning scheme we use is [SemVer](http://semver.org/).
2. Increase the version number in the `doc/source/conf.py` file.
3. Increase the version number in the `setup.py` file.
4. Increase the version number in the `pyproject.toml` file.
5. Increase the version number in the `.github_changelog_generator` file.
6. Run `github_changelog_generator -u didix21 -p mdutils`.
7. Run `python -m build`.
8. Upload package to pypi: `twine upload dist/*`.
