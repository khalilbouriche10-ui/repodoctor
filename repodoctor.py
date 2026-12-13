#!/usr/bin/env python3
"""repodoctor - audit and bootstrap maintenance docs for open source repos.

Usage:
    python repodoctor.py check [PATH] [--json] [--min-score N]
    python repodoctor.py init  [PATH] [--name NAME] [--author AUTHOR] [--dry-run]

Zero dependencies. Python 3.8+.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

__version__ = "0.1.0"

# (id, label, accepted file locations, weight, hint)
CHECKS = [
    ("readme", "README", ["README.md", "README.rst", "README.txt", "README"], 25,
     "Explain what the project does, how to install and use it."),
    ("license", "LICENSE", ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"], 25,
     "Without a license, nobody is legally allowed to reuse your code."),
    ("contributing", "CONTRIBUTING", ["CONTRIBUTING.md", ".github/CONTRIBUTING.md"], 15,
     "Tell newcomers how to propose changes."),
    ("conduct", "CODE_OF_CONDUCT", ["CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"], 10,
     "Set expectations for community behaviour."),
    ("security", "SECURITY", ["SECURITY.md", ".github/SECURITY.md"], 10,
     "Explain how to report vulnerabilities privately."),
    ("changelog", "CHANGELOG", ["CHANGELOG.md", "CHANGES.md", "HISTORY.md"], 10,
     "Keep a human-readable history of releases."),
    ("gitignore", ".gitignore", [".gitignore"], 5,
     "Avoid committing build artifacts and secrets."),
]

README_SECTIONS = ("install", "usage", "license")
README_MIN_CHARS = 300
README_BONUS = 0  # README quality produces warnings, not score changes.


def find_file(root, candidates):
    for name in candidates:
        if (root / name).is_file():
            return name
    return None


def readme_warnings(root, found):
    warnings = []
    if not found:
        return warnings
    text = (root / found).read_text(encoding="utf-8", errors="replace")
    low = text.lower()
    if len(text.strip()) < README_MIN_CHARS:
        warnings.append("README is very short (under %d characters)." % README_MIN_CHARS)
    for section in README_SECTIONS:
        if section not in low:
            warnings.append("README does not seem to mention '%s'." % section)
    return warnings


def run_check(root):
    root = Path(root)
    results = []
    score = 0
    for cid, label, candidates, weight, hint in CHECKS:
        found = find_file(root, candidates)
        if found:
            score += weight
        results.append({
            "id": cid, "label": label, "found": found,
            "weight": weight, "hint": hint,
        })
    readme = next((r for r in results if r["id"] == "readme"), None)
    warnings = readme_warnings(root, readme["found"] if readme else None)
    return {"path": str(root), "score": score, "results": results, "warnings": warnings}


def print_report(report):
    print("repodoctor report for %s\n" % report["path"])
    for r in report["results"]:
        mark = "OK  " if r["found"] else "MISS"
        extra = r["found"] if r["found"] else r["hint"]
        print("  [%s] %-16s %s" % (mark, r["label"], extra))
    for w in report["warnings"]:
        print("  [WARN] %s" % w)
    print("\nScore: %d/100" % report["score"])


# ---------------------------------------------------------------- templates

MIT = """MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

README = """# {name}

> One-line description of what {name} does.

## Install

```bash
# describe how to install {name}
```

## Usage

```bash
# show the most common command or code snippet
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

See [LICENSE](LICENSE).
"""

CONTRIBUTING = """# Contributing to {name}

Thanks for taking the time to contribute!

## Reporting bugs

Open an issue with: what you did, what you expected, what happened,
and your environment (OS, version).

## Proposing changes

1. Fork the repository and create a branch from `main`.
2. Make your change, with tests when it makes sense.
3. Make sure the existing tests pass.
4. Open a pull request describing what and why.

## Be kind

Everyone participating must follow the [Code of Conduct](CODE_OF_CONDUCT.md).
"""

CONDUCT = """# Code of Conduct

We want {name} to be a welcoming place for everyone.

## Our standards

- Be respectful and constructive, even when you disagree.
- Welcome newcomers and help them get started.
- Accept feedback gracefully.

Unacceptable: harassment, personal attacks, discrimination, publishing
other people's private information.

## Enforcement

Maintainers may remove comments, issues or contributions that violate these
standards. Report problems to the maintainers ({author}) via a private channel.
"""

SECURITY = """# Security Policy

## Reporting a vulnerability

Please do **not** open a public issue for security problems.
Use GitHub's "Report a vulnerability" button in the Security tab of this
repository, or contact the maintainers ({author}) privately.

We will acknowledge your report as soon as possible and keep you informed
about the fix.

## Supported versions

Only the latest release of {name} receives security fixes.
"""

CHANGELOG = """# Changelog

All notable changes to {name} are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Added
- Initial version.
"""

GITIGNORE = """__pycache__/
*.py[cod]
*.egg-info/
build/
dist/
.venv/
venv/
.env
.DS_Store
"""

TEMPLATES = {
    "readme": ("README.md", README),
    "license": ("LICENSE", MIT),
    "contributing": ("CONTRIBUTING.md", CONTRIBUTING),
    "conduct": ("CODE_OF_CONDUCT.md", CONDUCT),
    "security": ("SECURITY.md", SECURITY),
    "changelog": ("CHANGELOG.md", CHANGELOG),
    "gitignore": (".gitignore", GITIGNORE),
}


def run_init(root, name, author, dry_run=False):
    root = Path(root)
    created = []
    for cid, label, candidates, _w, _h in CHECKS:
        if find_file(root, candidates):
            continue
        filename, template = TEMPLATES[cid]
        content = template.format(name=name, author=author, year=date.today().year)
        created.append(filename)
        if not dry_run:
            (root / filename).write_text(content, encoding="utf-8")
    return created


def build_parser():
    p = argparse.ArgumentParser(
        prog="repodoctor",
        description="Audit and bootstrap maintenance docs for open source repos.")
    p.add_argument("--version", action="version", version="repodoctor " + __version__)
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("check", help="audit a repository")
    c.add_argument("path", nargs="?", default=".")
    c.add_argument("--json", action="store_true", help="machine-readable output")
    c.add_argument("--min-score", type=int, default=0,
                   help="exit with code 1 if the score is below this value")

    i = sub.add_parser("init", help="create missing maintenance files")
    i.add_argument("path", nargs="?", default=".")
    i.add_argument("--name", help="project name (default: folder name)")
    i.add_argument("--author", default="The maintainers", help="copyright holder")
    i.add_argument("--dry-run", action="store_true", help="show what would be created")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    root = Path(args.path).resolve()
    if not root.is_dir():
        print("error: %s is not a directory" % root, file=sys.stderr)
        return 2

    if args.command == "check":
        report = run_check(root)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print_report(report)
        return 1 if report["score"] < args.min_score else 0

    name = args.name or root.name
    created = run_init(root, name, args.author, args.dry_run)
    verb = "Would create" if args.dry_run else "Created"
    if created:
        for f in created:
            print("%s %s" % (verb, f))
    else:
        print("Nothing to do: all maintenance files already exist.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
