# Contributing to Alexandria

Anyone can [propose a collection](https://github.com/6529-Collections/6529-Alexandria/issues/new/choose) or check a published list. For a security issue, [report it privately](SECURITY.md).

## Propose a collection

Link to the catalogue and identify the files you would include. Explain how the archive allows people to read them. Give an estimate of the number of files and bytes, the cost of reading them and any gaps you expect. Distinguish fingerprints that the archive supplies from ones you computed yourself.

## Report a discrepancy

Link to the list and receipt. Identify the row, the public source, the command you ran and the two values you compared. Keep restricted files and personal information out of the report.

## Send a change

1. Branch from the latest `main`. Keep the change small enough for a reviewer to repeat your check.
2. Follow the [writing guide](AGENTS.md). Run `python tools/check_docs.py` and check the links to external sources.
3. Sign off each commit with `git commit -s` to certify the [Developer Certificate of Origin](https://developercertificate.org/).
4. Open a pull request. Describe what changed, what you checked and what remains uncertain.

Tito and the 6529 maintainers can merge through pull requests. Resolve review conversations and bring the branch up to date. GitHub requires the documentation, writing and signoff checks before a squash merge.
