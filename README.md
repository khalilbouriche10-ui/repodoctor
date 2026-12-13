# repodoctor

> Audit an open source repository and generate the maintenance files it is missing: README, LICENSE, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CHANGELOG and .gitignore.

Many open source projects lose contributors because the basics are missing: no license, no contribution guide, no way to report a vulnerability. **repodoctor** tells you in one command what is missing, scores your repository out of 100, and creates sensible starter files without ever overwriting yours.

- Zero dependencies, a single Python file
- Works on any repository, whatever the language
- CI friendly: `--min-score` and `--json`
- Safe: `init` never overwrites an existing file, and has a `--dry-run` mode

## Install

```bash
git clone https://github.com/khalilbouriche10-ui/repodoctor.git
cd repodoctor
python repodoctor.py --help
```

Or install it as a command:

```bash
pip install .
repodoctor --help
```

Requires Python 3.8 or newer.

## Usage

Audit a repository:

```bash
repodoctor check path/to/repo
```

```
repodoctor report for /path/to/repo

  [OK  ] README           README.md
  [OK  ] LICENSE          LICENSE
  [MISS] CONTRIBUTING     Tell newcomers how to propose changes.
  ...

Score: 50/100
```

Create the missing files (existing files are never touched):

```bash
repodoctor init path/to/repo --name "My Project" --author "Jane Doe"
repodoctor init --dry-run          # preview only
```

Use it in CI to keep a minimum standard:

```bash
repodoctor check . --min-score 80   # exits with code 1 below 80
repodoctor check . --json           # machine-readable report
```

### Scoring

| File | Points |
|------|--------|
| README | 25 |
| LICENSE | 25 |
| CONTRIBUTING | 15 |
| CODE_OF_CONDUCT | 10 |
| SECURITY | 10 |
| CHANGELOG | 10 |
| .gitignore | 5 |

repodoctor also warns when a README is very short or does not mention installation, usage or license.

## Development

```bash
python -m unittest -v
```

## Roadmap

- Issue and pull request templates
- Detect outdated badges and broken links in the README
- GitHub Action wrapper
- More license choices (Apache-2.0, GPL-3.0)

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## License

[MIT](LICENSE)
