# How much data can we identify before we download it?

The [OpenAIRE Graph release](https://zenodo.org/records/23496168) lists 70 files. Their sizes add up to 388,945,479,680 bytes, or 0.388945479680 TB. Each file has an MD5 value. We copied the [list](releases/openaire.tsv) and checked its arithmetic without downloading the graph. To verify those values against the files, someone still has to read the bytes.

On 29 December 2026 we revisited 2,733 leads from the [first survey](../verification/README.md). The first survey also included 105 leads with a defined scope. We retained those observations unchanged.

| Evidence across all 2,838 leads | First survey | Additional IDs | Either survey |
| --- | ---: | ---: | ---: |
| Size for a stated scope | 69 | 116 | 185 |
| Checksum evidence | 35 | 61 | 96 |

These counts measure leads. Several IDs can describe the same release. A size can cover an entire archive, a metadata export, a single PDF or a historical sample. A checksum lead can point to a published digest, a separate checksum file or a field in a catalogue. Keep the scope and date with each figure. Never add the TB column across leads.

## What we found again

The [search register](review.tsv) uses the same IDs as the [first register](../verification/screen.tsv). Each field has a source link and a description of what the source covers. Empty fields mean we did not establish the answer.

| Previous result | Leads | Evidence in this search | Still open in this search |
| --- | ---: | ---: | ---: |
| Unresolved | 1,847 | 805 new matches | 1,042 |
| Provisional | 886 | 458 on another page and 280 on the same page | 148 |

We made four searches per lead for the collection, technical documentation, checksums and storage figures. DeepSeek extracted claims from search excerpts. We required a matching phrase in a returned title or excerpt, then asked the same model in separate passes to check the attribution, quantities and scope. We excluded ambiguous figures during review. A custodian name alone did not qualify a collection. The search found 1,168 collection matches and 375 narrower matches. All remain provisional. For a repeat match we compared host and path, ignoring a leading www, trailing slash and query parameters. Another page can repeat the same underlying evidence.

The search yielded 484 counts, 1,011 access descriptions and 56 size figures. Of 44 checksum findings, 20 describe published values, nine describe separate files, ten describe API fields and five describe internal checks only. Reopen the linked source before relying on a figure. The underlying pages and search results can change. The offline checks cover the saved data and calculations.

## What we measured separately

We made 91 observations across four groups. Twenty-two concern leads still open in the search register. A measurement of a related object can help establish a useful next step while the proposed collection or custodian remains in doubt.

| Evidence | Leads | What to check |
| --- | ---: | --- |
| [Releases](releases/README.md) | 20 | File lists and headers, including two NARA catalogue ZIPs with CRC64NVME values |
| [Geography and climate](geo/README.md) | 29 | Product, scene and file checksums. Three Copernicus selections cover 5,536 products and 3.333809834598 TB |
| [Government publications](gov/README.md) | 26 | 729 resource sizes, 346 publisher hash fields and 20 individual PDF measurements |
| [Commons and DBpedia](commons/README.md) | 16 | Current files, historical releases, metadata and related samples |

Across the searches and these tables, 123 IDs have a size and 65 have checksum evidence. Seven size IDs and four checksum IDs already had evidence in the first survey. We exclude the Archive survey below, the related Commons samples for IDs 167 and 173, local hashes of government PDFs, internal checks alone and the transfer scenarios. Of the 346 government hash fields, only 61 name the algorithm. Confirm the algorithm and the exact file version before using a value.

The [Internet Archive survey](archive/README.md) measures 22 named deposits and 37 subject searches separately. Seven results cover one page only. The index can include derivatives. A subject match cannot establish custody or file identity.

We compared [59,268 distinct Commons file digests](commons/files.csv) with the first 554,319,993 entries of the [2017 Internet Archive journal](../../../historical/2017/README.md). The positive control passed. [No digest matched](commons/overlap.csv). A 2025 competition accounts for 52,313 files. The comparison leaves present Archive coverage open.

## How to use the figures

Start with OpenAIRE if the goal is to test a release with an existing file list. For a small independent check, repeat the [Christmas Island extract measurement](geo/geo.csv) at ID 926. We downloaded that dated file and reproduced the publisher MD5. For an institution with several catalogue formats, compare their resource identifiers before pricing a transfer. A checksum over a ZIP identifies different bytes from checksums over its contents.

The [116 scenarios](estimates.tsv) cover 58 leads. For 53 counts of records or descriptions we model one compact JSON line per entry using two [measured record formats](calibration/README.md). For five newspaper page counts we model [packaged scans and OCR text](calibration/NEWSPAPERS.md) separately. IDs 51 and 342 repeat one collection. IDs 203 and 2160 give different observations for the Swedish newspaper service.

Each row multiplies the cited count by the smallest group mean, the pooled bytes per unit and the largest group mean, then divides by one trillion. These are sensitivity tests. They assume the target resembles the sample and inherit any uncertainty in the count. Sample extremes provide no statistical guarantee. Measure the proposed target format before committing funds.

## Repeat the calculations

Run these commands from the repository root with Python 3.12. The [exporter](export.py) creates a new CSV with all 2,838 IDs. The search fields, separate observations, Archive queries, scenarios and previous results occupy different columns. The [checker](check.py) checks IDs, sizes, selected manifests and scenarios offline. Use its `--write` option to regenerate the estimates.

```sh
python census/research/scale/check.py
python census/research/scale/export.py alexandria.csv
```

One TB means 10¹² bytes. A TiB means 2⁴⁰ bytes. We keep the original unit for reported figures. For live queries use the instructions in each table's directory in a fresh working copy. Preserve the dated evidence when a release changes.
