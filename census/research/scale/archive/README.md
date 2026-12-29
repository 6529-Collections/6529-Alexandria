# What the Internet Archive index can measure

On 29 December 2026 we measured [59 searches](archive.csv) associated with leads from the previous survey. Twenty-two rows describe named Internet Archive deposits and 37 describe queries for text items with a matching subject phrase. Each result refers only to the items returned by the specified query. The measurements cannot establish the size of a source institution, its digital holdings or the share of its files preserved elsewhere.

## Three examples

| Lead and Archive deposit | Indexed items measured | Sum of indexed bytes |
| --- | ---: | ---: |
| 157 · [The Wikimedia Commons Gargle](https://archive.org/details/wikimediacommons) | 1,380 | 100,255,289,045,774 |
| 225 · [David Rumsey Map Collection](https://archive.org/details/david-rumsey-map-collection) | 111,788 | 1,592,853,494,600 |
| 568 · [Coleccion Arubiana](https://archive.org/details/arubiana) | 22,515 | 351,997,466,079 |

Use the [scrape API](https://archive.org/developers/search.html) link in each row to reproduce the selection. The query excludes collection records. A subject phrase can refer to a different place, person or topic. For example, the results for Chad can include a person with that name. A Canadian deposit can cover many publications outside a particular census. Confirm the subjects, custody and versions with the institution before using these figures for a project.

We followed cursors for leads 225, 568 and 2700. Other queries used one page of up to 10,000 items. Seven rows reached that cap with further results available. The records and bytes columns cover only that first page for these rows. We sum item_size once per identifier within each query and divide by one trillion for decimal TB. The index can include derivatives and restricted files. Leads 382 and 2693 share a deposit, as do 788 and 2624. Other queries can overlap. Avoid summing the rows.

## Check the evidence

The [examples](examples.csv) retain the initial index total, number included and SHA-256 of a local list for each query. Sort the returned identifiers by code point. Encode the identifier, tab, decimal item_size and LF in UTF-8 for each row. Hash their concatenation. This local digest covers the measured list of sizes.

For each row we inspected the [file metadata](https://archive.org/developers/md-read.html) for one example with SHA-1 and MD5. We considered up to three items closest to twelve files, breaking ties by identifier. We selected the largest eligible file in the first suitable item. Eligibility requires an original marker, no access restriction flag, both digest values and a name outside the excluded metadata suffixes in the script. An original marker can describe an uploaded ZIP or catalogue entry. Neither these examples nor the item totals supply a whole-collection SHA-256. We retrieved no media and did not independently verify the file bytes.

## Repeat the measurement

Copy the three Python scripts into a fresh directory. Run them there with Python 3.11 or later and requests installed. Keep the local caches for replay. The public index changes over time. Compare each new observation separately with the saved result.

```sh
python survey.py
python sample.py
python summarize.py
```
