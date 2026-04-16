#!/usr/bin/env python3
"""Clone all repositories from a GitHub organization."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from github import Auth, Github, GithubException


def clone_or_pull(name: str, clone_url: str, ssh_url: str, dest_dir: Path, use_ssh: bool) -> None:
    """Clone a repo into dest_dir, or pull if it already exists."""
    target = dest_dir / name
    url = ssh_url if use_ssh else clone_url

    if target.exists():
        print(f"  [pull]  {name}")
        result = subprocess.run(
            ["git", "-C", str(target), "pull", "--ff-only"],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"    Warning: pull failed — {result.stderr.strip()}")
    else:
        print(f"  [clone] {name}")
        result = subprocess.run(
            ["git", "clone", url, str(target)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"    Error: clone failed — {result.stderr.strip()}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clone or update all repositories from a GitHub organization."
    )
    parser.add_argument("org", help="GitHub organization name")
    parser.add_argument(
        "--dest",
        default=".",
        help="Destination directory (default: current directory)",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("GITHUB_TOKEN"),
        help="GitHub personal access token (or set GITHUB_TOKEN env var)",
    )
    parser.add_argument(
        "--visibility",
        choices=["all", "public", "private", "forks", "sources", "member"],
        default="all",
        help="Repository type filter (default: all)",
    )
    parser.add_argument(
        "--ssh",
        action="store_true",
        help="Use SSH URLs instead of HTTPS",
    )
    parser.add_argument(
        "--skip-archived",
        action="store_true",
        help="Skip archived repositories",
    )
    parser.add_argument(
        "--skip-forks",
        action="store_true",
        help="Skip forked repositories",
    )
    parser.add_argument(
        "--repo",
        help="Clone only this repository (by name)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List repos without cloning",
    )
    args = parser.parse_args()

    if not args.token:
        print(
            "Error: GitHub token required. Use --token or set GITHUB_TOKEN.",
            file=sys.stderr,
        )
        sys.exit(1)

    dest_dir = Path(args.dest).expanduser().resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    try:
        gh = Github(auth=Auth.Token(args.token))
        org = gh.get_organization(args.org)
    except GithubException as e:
        msg = e.data.get("message", str(e)) if isinstance(e.data, dict) else str(e)
        print(f"Error: {msg}", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching repositories for org: {args.org}")
    repos = list(org.get_repos(type=args.visibility))

    if args.repo:
        repos = [r for r in repos if r.name == args.repo]
        if not repos:
            print(f"Error: repository '{args.repo}' not found in org '{args.org}'.", file=sys.stderr)
            gh.close()
            sys.exit(1)
    if args.skip_archived:
        repos = [r for r in repos if not r.archived]
    if args.skip_forks:
        repos = [r for r in repos if not r.fork]

    print(f"Found {len(repos)} repositories → {dest_dir}\n")

    if args.dry_run:
        for repo in repos:
            flags = []
            if repo.archived:
                flags.append("archived")
            if repo.fork:
                flags.append("fork")
            suffix = f"  [{', '.join(flags)}]" if flags else ""
            print(f"  {repo.name}{suffix}")
        gh.close()
        return

    for repo in repos:
        clone_or_pull(repo.name, repo.clone_url, repo.ssh_url, dest_dir, use_ssh=args.ssh)

    gh.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
