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

## Releasing a new version

Releases are automated with GitHub Actions, and only maintainers can make them. The versioning scheme we use is [SemVer](http://semver.org/).

Every push to `master` updates a draft release with the merged PRs. The PR labels decide its version: `breakingchange` bumps the major version, `enhancement` the minor version, and anything else the patch version.

**Don't change the version number or `CHANGELOG.md` by hand**, the workflow does it.

### 1. Check that `master` is ready

- The milestone has no open issues or PRs.
- The checks pass on the latest commit of `master`.
- The draft in [Releases](https://github.com/didix21/mdutils/releases) has the expected version and lists all the merged PRs. If something is wrong, fix the PR labels and run the **Release Drafter** workflow again.

### 2. Prepare the release

Run the [Prepare release](https://github.com/didix21/mdutils/actions/workflows/prepare-release.yml) workflow on `master`, from the Actions tab or with:

```
gh workflow run prepare-release.yml --ref master
```

It runs the tests, updates the version and `CHANGELOG.md`, builds the package, attaches it to the draft release and pushes a `Bump version to vX.Y.Z` commit to `master`.

From here until the release is published, **don't merge anything into `master`**. The tag is created from `master` when you publish, so it would include changes that aren't in the package.

### 3. Review the draft

- The `.whl` and `.tar.gz` files are attached and have the new version in their names.
- The release notes mention any change that users may notice, such as different output or new warnings. Edit them at this point, because each push to `master` regenerates the draft.

### 4. Publish

Edit the draft release, select **Set as the latest release** and publish it. This creates the tag and starts the [Publish release to PyPI](https://github.com/didix21/mdutils/actions/workflows/publish.yml) workflow, which uploads the attached files to [PyPI](https://pypi.org/project/mdutils/).

**This can't be undone**: PyPI doesn't allow uploading the same version twice.

If the upload fails, fix the cause and run the workflow again with the release tag:

```
gh workflow run publish.yml -f tag=vX.Y.Z
```

Finally, check that the new version is on PyPI and close the milestone.
