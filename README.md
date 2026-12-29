# Alexandria

**A work by [Tito Jankowski](https://6529.io/tito) · [The Memes, Card #593](https://6529.io/the-memes/593) · 28 December 2026**

Tito Jankowski asks a question about the past. If someone shows you a digital file in 2050, how can you tell whether those exact bytes existed in 2026?

Tito’s answer is to publish a dated list of fingerprints while the files are still available. Anyone with a copy can compute its SHA-256 fingerprint and search the list. A match ties the bytes to the date of the record. A photograph can predate its scan by a century. The record tells you when the scan already existed.

Tito conceived Alexandria, made the card, developed the census and receipt methods and published the first lists. Read his [proposal](https://alexandria-check.netlify.app/proposal/) and [working record](collections/README.md).

We expect Alexandria to become an ongoing workstream of the [6529 Network Museum](https://6529.io/museum/network), with Tito leading the artistic and archival work. [Card #593](editions/001.md) starts with Internet Archive video. Tito envisions a [series of Meme Cards](https://6529.io/waves/b38288e6-ca9d-45ce-8323-3dc5e094f04e?serialNo=1783744), each bringing another collection into the record.

## Try Tito’s example

Tito chose a frame from *Lost Landscapes of Detroit*. With [uv](https://docs.astral.sh/uv/) installed, run this from the repository root.

```sh
uv run --locked python tools/verify.py --example
```

The command retrieves [one thumbnail](https://archive.org/download/LostLandscapesOfDetroit2010/LostLandscapesOfDetroit2010.thumbs/LostLandscapesofDetroit2010_001740.jpg) from the Internet Archive and checks the records here. Look for `Match: lost-landscapes`. The fingerprint begins with `009dfb59`. The earliest Bitcoin header in the two receipts for that list dates to 21 December 2026.

To check the records without requesting the image, omit `--example`. The first run installs the locked dependencies. [Repeat the checks](docs/verification.md) to verify the public copies, compare Bitcoin headers or look up a file on your own computer.

## Check the same frame in 2017

The [Internet Archive recovery](historical/2017/README.md) traces the Detroit thumbnail and 6,425 other distinct SHA-1 values from Tito’s three film lists to a Bitcoin commitment dated 10 May 2017. You can check all 6,426 proofs offline after installing the dependencies.

```sh
uv run --locked --offline python historical/2017/bundle.py
```

## Published lists

| Tito’s collection | Rows | Earliest Bitcoin block in the receipt | UTC date |
| --- | ---: | ---: | --- |
| [Project Gutenberg](https://ardrive.net/lRjS5W2E-yG89qFoDJn5N_-1K5dOPkqK83kVqlf8GSo) | 78,240 | 980110 | 14 Dec 2026 |
| [Lost Landscapes](evidence/lists/lost-landscapes.tsv) | 1,104 | 981022 | 21 Dec 2026 |
| [Coronet Films](evidence/lists/coronet.tsv) | 5,954 | 981662 | 26 Dec 2026 |
| [Commercials](evidence/lists/commercials.tsv) | 4,021 | 981664 | 26 Dec 2026 |

A row represents a distinct file fingerprint within a list. One film can have many files. The [evidence index](evidence/index.json) gives the original locations, digests, twelve receipts and nine Bitcoin headers. Seven receipts cover earlier catalogue records that use identifiers supplied by the Internet Archive.

## Continue the work

| Task | Start here |
| --- | --- |
| Explore the proposed census and how collectors can find the evidence | [Work plan](PLAN.md) |
| Rehearse the Bitcoin and Ethereum record for the next Alexandria card | [Publication rehearsal](publication/README.md) |
| Run the census and reproduce the film list format | [Tito’s census and the list builder](tools/census/README.md) |
| Implement a second reader | [Technical specification, draft v1](SPECIFICATION.md) |
| Follow the first card’s commitments and spending | [Edition 001](editions/001.md) |
| Prepare the next annual record | [Publication procedure](docs/publication.md) |
| Trace the work to its authors and sources | [Credits and history](CREDITS.md) |
| Report a discrepancy or propose a collection | [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) |

The [Apache License 2.0](LICENSE) covers the new code and documentation. Tito released his [census software](tools/census/LICENSE) into the public domain. The archives and artists retain their rights in the source material. The repository holds fingerprints and supporting records. The films and books remain with their custodians.
