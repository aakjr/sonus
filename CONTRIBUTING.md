# Contributing to Sonus

Thank you for your interest in contributing to Sonus!

Bug reports, improvements, documentation updates, and thoughtful feature proposals are welcome.

## Getting started

1. Fork the repository on GitHub.
2. Clone your fork.
3. Create a branch for your changes.
4. Set up the development environment.
5. Make and test your changes.
6. Submit a pull request.

## Development setup

```bash
git clone https://github.com/aakjr/sonus.git
cd sonus
./setup.sh
```

Alternatively, create a virtual environment and install the dependencies manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Guidelines

- Keep changes focused and reasonably small.
- Follow the existing code style and project structure.
- Prefer clear, readable code over unnecessary complexity.
- Avoid adding dependencies unless they are needed.
- Update documentation when behavior or setup instructions change.
- Test your changes before opening a pull request.
- Do not commit virtual environments, credentials, private keys, or machine-specific files.

## Reporting bugs

When reporting a bug, include:

- Your operating system and Python version.
- The steps needed to reproduce the issue.
- The expected behavior.
- What happened instead.
- Relevant error messages or debug output.

Remove personal information and secrets from logs before posting them.

## Pull requests

Please describe:

- What the change does.
- Why the change is useful.
- How you tested it.
- Any limitations or follow-up work.

Be respectful and constructive when reviewing or discussing contributions.
