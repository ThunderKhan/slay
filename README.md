# slay

A developer disk cleaner written in [Blood](https://github.com/anomalyco/blood), planned as a feature-complete rewrite of [npkill](https://github.com/voidcosmos/npkill).

**Foundation stage.** The Blood CLI supports read-only browsing and Linux batch deletion. Review --dry-run output before removing anything. Batch deletion is permanent. Use slay -p to list profiles. Sensitive results are hidden by default. Never assume a match is safe to delete. No installer exists yet. The release target includes the full terminal experience, profiles, automation and public API.

- [Documentation](docs/01_INDEX.md) · [Compatibility contract](docs/contract.md)
- [Tickets](docs/11_IMPLEMENTATION_PLAN.md) · [Current state](STATE.md)
- [Contributing](AGENTS.md) · [Engineering](ENGINEERING.md)

A matched directory can contain valuable work. Review its path and project before authorizing removal. Size estimates cannot guarantee reclaimed space.

[MIT](LICENSE) · See [upstream attribution](docs/NOTICE.md).
