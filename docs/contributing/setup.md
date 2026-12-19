# Setup

Thank you for your interest in contributing to this project!

Follow these steps to set up your environment for development.

!!! note "Prerequisites"
    This guide assumes you have basic familiarity with Python development, including using `uv`,
    virtual environments, and `git`. These core concepts are beyond the scope of this documentation.


!!! warning "Python Version Requirement"
    The project supports Python 3.11.5 and above.
    CI currently tests Python 3.11 through 3.15. Python 3.14 is used for linting.


We welcome various types of code contributions to `recipe-scrapers`, including:

- Bug fixes
- New recipe site scrapers
- Performance improvements
- Feature enhancements
- Test coverage improvements


## Fork the Repository

1. Navigate to [our repository on GitHub](https://github.com/hhursev/recipe-scrapers).
2. Click the "Fork" button in the top right corner to create your own copy of the repository.


## Clone Your Fork

```sh
git clone https://github.com/<your-username>/recipe-scrapers.git
cd recipe-scrapers
```

## Set Upstream Remote

!!! tip "Upstream Remote"
    Setting the upstream remote allows you to sync changes from the original repository to your fork.
    This is useful to keep your fork up-to-date with the latest changes.

```sh
git remote add upstream https://github.com/hhursev/recipe-scrapers.git
```


## Install uv

Development uses [uv](https://docs.astral.sh/uv/) to manage Python environments and dependencies.
Install it using the [official installation instructions](https://docs.astral.sh/uv/getting-started/installation/).

=== "macOS / Linux"
    ```sh
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Windows"
    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

!!! tip "Virtual Environment"
    `uv sync` creates and manages the project virtual environment in `.venv`; no manual activation is required.

## Install Dependencies

Install the required development dependencies using `uv`:

```sh
uv sync --all-extras
```

This installs the package together with the optional extras listed in `pyproject.toml`:

- `online`: `requests`, used by `generate.py` and `scripts/update_test.py` to download recipe pages
- `tests`: unittest helpers and coverage tools
- `docs`: MkDocs and related documentation packages
- `linters`: pre-commit, Black, and Flake8

Our `pyproject.toml` file lists the installed dependencies and their purposes.


## Development Workflow

Create a new branch for your changes:
```sh
git checkout -b fix/your-fix-name     # for bug fixes
# or
git checkout -b site/website-name     # for new site scrapers
# or
git checkout -b docs/your-addition    # for docs updates
# or
git checkout -b feature/feature-name  # for new features
```

After making your changes, commit them:

```sh
git add -p  # Review changes before adding them
git commit -m "meaningful commit message"
git push origin your-branch-name
```

### Pre-commit Hooks

The project uses pre-commit hooks to ensure code quality and consistency. Install the hooks once
after cloning:

```sh
uv run --extra linters pre-commit install
```

After that, the hooks run when you commit changes. You can also run them against the whole tree:

```sh
uv run --extra linters pre-commit run --all-files
```

The hooks currently cover:

- YAML and JSON formatting checks
- `uv.lock` consistency
- Code formatting with Black
- Linting with Flake8


## Syncing Your Fork

To keep your fork up-to-date with the original repository, you can fetch and merge changes from
the upstream remote:

```sh
git fetch upstream
git merge upstream/main
```

Then create a Pull Request back to the [main repository](https://github.com/hhursev/recipe-scrapers)
from your fork.


If you have troubles check out [Submitting a Pull Request](#submitting-a-pull-request).


## Submitting a Pull Request

1. Navigate to your fork on GitHub.
2. Click the "New pull request" button.
3. Ensure the base fork is the original repository and the base branch is `main`.
4. Describe the change and submit the pull request.


## Thank you for contributing!

### What happens after a PR

When you submit your PR:

1. Our CI suite will run against your code to ensure everything works as expected. You can run the
tests locally before submitting:
```sh
uv run --extra tests python -m unittest
# or
uv run --extra tests python -m unittest_parallel --level test
# coverage (parallelized)
uv run --extra tests python -m unittest_parallel --level test --coverage-branch --coverage-rcfile pyproject.toml
# coverage (sequential fallback)
uv run --extra tests coverage run -m unittest && uv run --extra tests coverage report
```

    To run the fixtures for one site, match the host directory name:
```sh
    uv run --extra tests python -m unittest -k bbcgoodfood.com -v
```

2. Community members and core contributors will review your code. They may:
    - Request changes or improvements
    - Suggest alternative approaches
    - Provide feedback on test coverage
    - Ask for documentation updates

3. Once approved, a core contributor will merge your PR
    - Your contribution will be included in the next release
    - Tackle any follow-up improvements in subsequent PRs

Don't worry if your first PR needs some adjustments - this is normal and part of the collaborative
development process!
