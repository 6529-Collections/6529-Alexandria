# Which collections are worth checking next?

A useful first test is the German National Library’s export of 39,019,192 title records. One dated file holds the catalogue in about 4.97 GB. A second team can check the same bytes without moving the books. For a different test, the Met publishes a SHA-256 for a version of its catalogue CSV. [Two fresh reads matched](culture/met.md). The API and CSV differed by one object ID. The [first ten pilots](priorities.md) put these two questions first.

## Read the survey

The [screening table](screen.tsv) follows all 2,838 candidate pairs from the [first survey](../first-round.md). The ID is the original data row number, starting at one. Names remain search terms until a source establishes the identity. The survey date is 29 December 2026. The public sources describe different dates, versions and scopes. No row adds a collection to Tito Jankowski’s [published lists](../../../collections/README.md).

| Evidence level | Leads | With counts | With sizes | With access information | With checksum information |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scoped source checks | 105 | 100 | 51 | 105 | 31 |
| Provisional web matches | 886 | 373 | 18 | 710 | 4 |
| Unresolved | 1,847 | 0 | 0 | 0 | 0 |

These columns count populated fields in the screening table. A blank means unknown. The last row counts accepted observations, leaving the underlying holdings unknown. The checksum column includes local checks of catalogue responses and algorithm labels. Only some sources supply actual values for the underlying files.

- **Scoped.** Read the [library and museum checks](culture/README.md) and [additional institutional observations](culture/extra.csv). Compare the [release and manifest measurements](scales/README.md). Together these contain 112 observations across 105 leads. Several IDs have more than one observation. The screening table selects one scope for ease of comparison. The source tables retain alternatives, qualifications, methods and links. A parent, subset or derivative can inform a lead without confirming the entire proposed collection.
- **Screened.** A search excerpt supports a possible connection between an institution and its digital collection. Check the linked source in the original language before using a figure. The labels, translations and narrowness of the match can be wrong. Treat every value on these rows as provisional.
- **Unresolved.** The evidence did not establish the collection and custodian together. Review translations, variant names, physical holdings, collection boundaries and local partners. A failed search cannot establish absence.

## How the search worked

DeepSeek V4.1 Flash used two web searches per candidate through OpenRouter. The second looked for release sizes, bulk access and checksums or tried an alternate identification. A further 1,992 leads received a search using shorter or local-language terms. The 7,668 searches returned 23,004 results including repetitions. Multiple searches can return the same page.

Automated readers proposed claims and short supporting passages. We matched those passages against returned titles or excerpts after Unicode normalization, case folding and whitespace normalization. A further model pass reviewed the candidate, proposed fields and cited excerpts for source authority and scope. We withheld ambiguous sizes and several mismatched parent collections during review. The same model performed multiple passes. Its agreement cannot substitute for corroboration by a custodian.

The [source index](sources.tsv) links candidate claims to URLs and SHA-256 values of the search text used for that reference. The digest covers the first 7,500 Unicode code points of the returned excerpt, or 5,900 for a localized search, encoded as UTF-8. It identifies the input to the reader. It cannot authenticate the original page or any archived object. Some candidate fields were dropped or superseded by more precise observations. The screening table records the selected sources per field. The source index retains the earlier search references. A changing search index prevents exact replay from the public URL alone.

## Compare like with like

- **Counts.** Keep a unit and scope with each value. A file, a title and a page represent different things. Read lower bounds and dates in the scope and notes. Never add aliases, editions, aggregate records and their components. The `compare_with_id` field suggests a few pairs to inspect for duplication.
- **Size.** One decimal TB is one trillion bytes. Divide a published byte length by that number. Convert binary units using powers of 1,024. Preserve compression and the boundary between catalogue files and works. The transfer column multiplies decimal TB by $20 under the [illustrative cost model](../../tools/capacity/README.md). It represents one outbound transfer at $0.02 per GB. It excludes all other costs and discounts.
- **Access and hashes.** Review permissions, versions and costs before requesting data. An API can serve catalogue records alone. A directory checksum, a multipart checksum and a whole-file SHA-256 answer different questions. Keep the publisher’s reported checksum and an independent local read separate.
- **Coverage.** The [Internet Archive catalogue comparison](ia/README.md) found 22 collection candidates and 330 additional custodian matches among 100,353 collection records. For the other 2,486 leads the screen found no qualifying candidate. The result count for each example refers to indexed Archive items. Never divide this by the source count to infer coverage.
- **Historical comparison.** We checked [82 Commons fingerprints](scales/history/README.md) against the first 2017 commitment. None matched. This check concerns the supplied SHA-1 values at a specific date. It leaves current file coverage open.

The `next_check` field gives a research task for every row. Before committing funds, ask a local reviewer and a subject specialist to apply the [assessment method](../../methodology/README.md). Keep rights, safety and community review separate from cost. Recheck the same snapshot with a second reader before counting any new coverage.

Run `python census/research/verification/check.py` from the repository root. The [offline check](check.py) compares IDs, names, evidence links, count units, TB conversions, candidate hits and pilot ranks. It checks the internal consistency of the saved observations. Repeat each live source check before relying on a claim.
