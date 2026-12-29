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
- **No performance claims**, numbers or "faster"/"smaller" summaries: the generated reports are that record.
- Credit an outside contribution with the existing `Thanks to …` form, naming the contributor's own pull request or report.

## Filing it

Add a fragment as [`changelog.d/README.md`](../../changelog.d/README.md) describes, never a direct edit of `CHANGELOG.rst`. Released sections follow the same rules; when editing one, keep its heading and date, and what someone upgrading across versions needs: breaking changes, migration steps, dropped Python versions, raised dependency minimums and data-format changes.
