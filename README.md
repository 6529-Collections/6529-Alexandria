# 6529 Alexandria

In 2050, someone shows you a digital scan of a photograph from 1945. Did anyone have that exact file in 2026?

[Alexandria](https://6529.io/the-memes/593), Meme Card #593 by [Tito](https://6529.io/tito), asks people to fingerprint the human record, one collection at a time. A fingerprint is a short string of letters and numbers that a program computes from the bytes of a file. Alexandria uses SHA-256.

## Check a published list

Tito published a [list of 1,104 fingerprints](https://ardrive.net/B48326QQj2zTLFfsCmG5jhTRIiiMHM0Wj39RDXbROYo) for the Prelinger Archives’ *Lost Landscapes* films. The [receipt](https://ardrive.net/4bXZYPBqHZn_Vr7IHgM_QckoQlM4yTNE9jH64dZvyxo) gives the SHA-256 of the list itself.

1. Save the list without changing its line endings. Compute its SHA-256 and compare it with the first line of the receipt. The value starts with `b7a7a731` and ends with `6c64c575`. Compare all 64 characters.
2. Compute the SHA-256 of your copy of a film file. Look for the result in the first column. The second column holds the SHA-1 identifier the Internet Archive uses.
3. Check the date separately. [Tito’s walkthrough](https://lost-landscapes-test.netlify.app/) shows the evidence for the date of this list.

A match on a list with a verified date gives evidence that those bytes existed by that date. A scan made in 2026 can show a photograph from 1945. The list cannot tell you who took the photograph or whether the scene was real. A new scan of the same photograph can produce a different fingerprint.

## Follow the work

The [card](https://6529.io/the-memes/593) calls for a first edition covering Internet Archive video files and version 1 of the technical specification. The *Lost Landscapes* test covers a subset of those files. [Tito’s progress report](https://alexandria-progress.netlify.app/) lists other collections and the work remaining on each.

Read the [proposal](https://alexandria-check.netlify.app/proposal/) for the history of the work. See [Contributing](CONTRIBUTING.md) to propose a collection or report a discrepancy. The [Apache License 2.0](LICENSE) covers contributions to this repository. Each archive sets its own terms for the files it holds.
