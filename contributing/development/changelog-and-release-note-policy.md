# Changelog and release-note policy

**The changelog is for people who install and call the package, and each release must be skimmable.** Most changes get no entry.

## What gets an entry

Only what makes a user do something or notice a difference:

- public API or behaviour that is new, changed or fixed;
- what gets installed or how: wheels for a platform or interpreter, files in a distribution, dependency bounds, supported Python versions;
- documentation only when it is a new page or example a user would look for, or corrects guidance that would have led them to do the wrong thing.

Everything else gets **no fragment**: CI, tests, refactors, developer and release tooling, benchmarks and reports, lock-file and hook bumps, contributor memory and `prototypes/`, the paper, and other documentation edits (wording, layout, figures, badges, project lists, re-measured numbers). When in doubt, leave it out; Git keeps the history.

## Writing an entry

- **One sentence**, two only when the reader has to act. Say what changed for them, not how or why it was built. Link the docs page that holds the details instead of summarizing it.
- **One bullet per outcome**, not per commit or pull request. A follow-up to an unreleased change edits that fragment.
- **No performance claims**, numbers or "faster"/"smaller" summaries: the generated reports are that record.
- Credit an outside contribution with the existing `Thanks to …` form, naming the contributor's own pull request or report.

## Fragments

Each entry is a fragment file, never a direct edit of `CHANGELOG.rst`, so concurrent pull requests do not conflict. `changelog.d/README.md` carries the mechanics; `make changelog` previews the section.

**The directory sets the [release level](../workflows/prepare-and-publish-code-release.md#rewrite-the-changelog):**

- `breaking-changes/`: a changed exported name, signature or documented semantic (major). Answers that move because data or the shortcut index was rebuilt are not breaking: [result stability](../../docs/result_stability.rst) promises none across data releases.
- `new-features/`: something newly callable, such as a name, parameter, command or option (minor).
- `changed/`: a compatible change in behaviour or in what gets installed, including a dropped Python version or raised dependency minimum (minor).
- `bug-fixes/`: something that was wrong, including a distribution missing a file it was meant to contain (patch).
- `documentation/`: see above (patch).

Historical release sections keep their form.
