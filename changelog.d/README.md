# Changelog fragments

One file per user-facing change, instead of every change editing the same section of `CHANGELOG.rst`. Concurrent pull requests then never contend on the changelog, because no two of them touch the same lines.

Most changes need none: the [changelog policy](../contributing/development/changelog-and-release-note-policy.md) says what earns one. Add one file per atomic outcome under the section where the bullet will
be published:

- `changelog.d/breaking-changes/<slug>.rst` — incompatible public API or documented behavior; a dropped Python version or raised dependency minimum is `changed/`, and answers that move because data or the shortcut index was rebuilt are not breaking, since [result stability](../docs/result_stability.rst) promises none across data releases
- `changelog.d/new-features/<slug>.rst` — something newly callable: an exported name, parameter, command or option
- `changelog.d/changed/<slug>.rst` — compatible changes to existing behavior, dependencies, Python support, what a distribution contains or which wheels are published, or data formats
- `changelog.d/bug-fixes/<slug>.rst` — corrections of previously wrong behavior, including a distribution missing a file it was meant to contain
- `changelog.d/documentation/<slug>.rst` — user-facing documentation changes

The directory decides the placement and the [release level](../contributing/workflows/prepare-and-publish-code-release.md#rewrite-the-changelog), so the text never says where it goes. `<slug>` is kebab-case — lowercase letters, digits and single hyphens, enforced rather than merely asked for — and describes the change, not the branch or the issue; the same slug may not appear in more than one section. Two names differing only in case would be two fragments on Linux and one file on macOS or Windows, which is how a bullet disappears on someone else's checkout.

A fragment holds the bullet text only, on one line, without the leading `* `. One bullet per change — a feature delivered over several commits is still one fragment, amended in place rather than joined by a second one.

```bash
uv run python -m scripts.changelog_fragments
```

prints the pending release section as it will read once assembled. The section is generated from fragments and is not kept as an empty placeholder in `CHANGELOG.rst` between releases. `--check` validates without printing; the test suite runs the same validation, so a malformed fragment fails CI rather than a release.

`CHANGELOG.rst` remains the published artifact. A fragment left behind cannot be published: `make release` and the release job both run `--check --require-consumed` before anything irreversible happens.
