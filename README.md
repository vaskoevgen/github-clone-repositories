# github-clone-repositories

Clone or update all repositories from a GitHub organization with a single command.

## Requirements

- Python 3.10+
- Git
- [PyGithub](https://pygithub.readthedocs.io/) — official GitHub API client

## Setup

**1. Create and activate a virtual environment:**

```bash
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows
```

**2. Install dependencies:**

```bash
pip install -r requirements.txt
```

**3. Get a GitHub personal access token** with `repo` scope (or `public_repo` for public-only):  
**GitHub → Settings → Developer settings → Personal access tokens**

Export it as an environment variable:

```bash
export GITHUB_TOKEN=ghp_your_token_here
```

## Usage

```bash
python clone_org_repos.py <org> [options]
```

### Examples

```bash
# Clone all repos into the current directory
python clone_org_repos.py my-org

# Clone into a specific folder
python clone_org_repos.py my-org --dest ~/code/my-org

# Use SSH instead of HTTPS
python clone_org_repos.py my-org --ssh

# Public repos only, skip forks and archived
python clone_org_repos.py my-org --visibility public --skip-forks --skip-archived

# Clone a single repository
python clone_org_repos.py my-org --repo my-repo

# Preview what would be cloned without touching disk
python clone_org_repos.py my-org --dry-run
```

## Options

| Flag | Default | Description |
|---|---|---|
| `--repo <name>` | — | Clone only this repository by name |
| `--dest <path>` | `.` | Directory to clone repos into |
| `--token <token>` | `$GITHUB_TOKEN` | GitHub personal access token |
| `--visibility` | `all` | Filter by type: `all`, `public`, `private`, `forks`, `sources`, `member` |
| `--ssh` | off | Use SSH clone URLs instead of HTTPS |
| `--skip-archived` | off | Skip archived repositories |
| `--skip-forks` | off | Skip forked repositories |
| `--dry-run` | off | List repos without cloning |

## Behavior

- **First run**: clones every matching repository.
- **Subsequent runs**: runs `git pull --ff-only` on repos that already exist locally — safe to run on a schedule. If the local branch has diverged (e.g. you made local commits), the pull is skipped with a warning and your changes are left untouched.
- Repositories that fail to clone or pull print a warning and continue; the script does not exit early.
