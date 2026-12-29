# First ten preservation tests

These are proposed priorities for investigation alongside [Tito Jankowski’s work on Internet Archive video](../../../editions/001.md). The first card has its own budget and scope. This list makes no claim on that budget.

We put the first two tests together because they answer different questions. For the German National Library, what does it cost to read one large catalogue export? For the Met, can a reader reuse an existing full-file SHA-256 and verify it against a fresh copy? Neither test requires retrieving the works the catalogue describes.

## Where to start

The order reflects the potential gain from dating a particular version, the cost of the smallest informative test and the time required for a second person to check it. The amounts use the [transfer assumption](../../tools/capacity/README.md) of $20 per decimal TB. They price only the indicated bytes crossing a provider boundary once. An open download can have zero charge to the recipient.

| Rank and lead | What an additional record can preserve | Size and illustrative transfer | First test |
| --- | --- | --- | --- |
| 1 · 39 | [German National Library](https://data.dnb.de/opendata/). The state of 39,019,192 bibliographic records on 13 October 2026. | 4.967 GB compressed, $0.10 | Compare the dated HDT export with any existing receipt. Verify the exact compressed bytes and preserve the format description. |
| 2 · 294 | [The Met](https://api.github.com/repos/metmuseum/openaccess/contents/MetObjects.csv?ref=458df4faa08b38e44f80d36396c7153914f7e15a). Changes to object descriptions and attribution between releases. | 341.5 MB CSV, under $0.01 | [Two reads matched the Git LFS SHA-256](culture/met.md). The API listed one additional object. Repeat at the next release. |
| 3 · 421 | [NOAA daily climate archive](https://www.ncei.noaa.gov/pub/data/ghcn/daily/). The version of a changing historical series available on a given date. | 3.83 GB gzip, $0.08 | Check version and length before and after the read. Retain a dated inventory to distinguish revisions at a reused filename. |
| 4 · 9 | [Smithsonian](https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/index.txt). An inventory across 37 units without transferring their media. | 46.99 GB of metadata, $0.94 | Ask for full-object checksums and versions. Read a sample beside storage. CRC64NVME labels alone cannot supply the desired SHA-256 values. |
| 5 · 107 | [Chronicling America](https://www.loc.gov/collections/chronicling-america/datasets/). Newspaper OCR can change while the page image stays the same. | Batch size unknown | Select one reprocessed batch. Compare the same issue, edition, page, OCR version and scan against the [Archive candidate](ia/candidate-counts.csv). |
| 6 · 385 | [OpenStreetMap](https://planet.openstreetmap.org/pbf/). A dated account of changes to the represented world. | 96.57 GB weekly PBF, $1.93 | Establish which exact version already has a stronger public proof than its MD5 sidecar. Keep regional extracts separate. |
| 7 · 170 | [Wikidata](https://dumps.wikimedia.org/wikidatawiki/entities/20261228/). A versioned record of statements and identifiers as a connected whole. | 104.83 GB compressed, $2.10 | Compare the specific dump and its published checksums with other mirrors. Prioritize an independent date if the bytes already survive elsewhere. |
| 8 · 90 | [OpenAlex](https://openalex.s3.amazonaws.com/data/jsonl/manifest.json). A research graph whose links, classifications and retractions change over time. | 755.51 GB JSONL snapshot, $15.11 | Freeze the partition manifest and compare two versions. Test one partition before pricing a complete read. |
| 9 · 114 | [Louvre](https://collections.louvre.fr/en/page/documentationJSON). Version history for interpretation, attribution and provenance. | Full export unknown | Ask for a dated export. Check a stratified set of records and compare image files independently of catalogue JSON. |
| 10 · 308 | [End of Term 2024](https://eotarchive.org/data/). Evidence for a major transition in US government websites. | 2.29 PB of WARC files, $45,800 | Start with partners’ existing inventories and proof dates. The Internet Archive already participates. Avoid a full transfer until a specific gap is demonstrated. |

## How the order can change

The most consequential missing inputs are current exact file overlap, usable earlier dates, permission and the existence of versioned full-object checksums. A match in an aggregator can reduce the value of another copy while leaving real value in an independent date. No catalogue hit earns a uniqueness score.

For each proposed snapshot, identify the exact versions and separate three sets. Count bytes with usable earlier evidence, bytes with reusable digests but no satisfactory date, and bytes needing a fresh read. Price the last set plus an independent sample of the second. Report inaccessible or unidentified versions separately. Divide the cost by newly evidenced files and TB only after measuring those denominators.

One example shows why the order is provisional. Moving the entire End of Term snapshot at the assumed price costs $45,800 in egress. If partners can document 99% of the bytes and only the remaining 1% must cross that boundary, the transfer component falls to $458 before sampling. The 99% is a scenario. An inventory can move this project up the list without a new GPU.

If a collection faces imminent loss, start a preservation discussion immediately. If a high-ranked export already has an independently checkable timestamp and durable copies, move to its gaps. If the evidence concerns people or communities who have not agreed to publication, pause release and seek their guidance.
