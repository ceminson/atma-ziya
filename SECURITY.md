# Security Policy

## Local-First & Zero Telemetry
- `atma-ziya` runs **100% offline** for all `audit` and `demo` commands using Python's standard library only.
- Manuscript text never leaves your machine during offline auditing.
- `install` backs up existing configuration files (`~/.atma-ziya/backups/<timestamp>/`) before writing and never overwrites unrelated MCP servers.

## Reporting a Vulnerability
If you find a parsing bypass, unsafe file-handling edge case, or installer bug, please open a private security advisory on GitHub or report it responsibly without including unpublished manuscript data.
