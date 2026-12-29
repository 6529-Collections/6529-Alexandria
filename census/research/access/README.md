# Which collections can we measure?

The [Library of Congress Sanborn Maps manifest](https://loc-sanborn-maps.s3.amazonaws.com/manifest.json) contains 607,892 rows. On 29 December 2026 we found 440,050 distinct object keys totaling 148,617,094,813 bytes. Every repeated key agreed on byte length. Another row supplied the MD5 for each of the 352 blanks. This left 436,821 distinct MD5 values. Several keys can identify copies of the same content. The listing includes side files.

We read the manifest. We did not download the maps. A publisher checksum tells us what value to expect when we do. To repeat the count, see the [US reader](usdata/reproduce.py) and the [first 50 sorted Sanborn keys](usdata/files.csv).

## Access tests

We revisited all 46 API, bulk and inventory leads from the [previous search](../inventories/search.tsv). For 33 we measured a public response, listing or file, sometimes through another route. Six have documentation only, three require access and four remain unconfirmed. A live catalogue can still point to an unavailable file.

| Results | What the measurements cover |
| --- | --- |
| [US public data](usdata/results.csv) | NARA lists 164 nonempty objects under the ZIP prefix totaling 678,884,755,231 bytes. The [headers](usdata/files.csv) include 154 full-object CRC64NVME values. |
| [Libraries in Asia](asia/results.csv) | Japan's National Diet Library lists 33 ZIP packages. Each [CRC32](asia/files.csv) covers the first TSV member. Singapore IDs 337 and 2172 refer to the same metadata CSV. |
| [Research catalogues](catalogues/results.csv) | Mogadishu University contributed 102 files with MD5 values to one repository community. The [file list](catalogues/files.csv) also includes ten original bitstreams from Zambia and twenty Hungarian PDF lengths. |
| [France, Luxembourg and Switzerland](france/results.csv) | Twelve linked images for one Louvre sculpture total 2,915,237 bytes. Luxembourg supplied [two catalogue SHA-1 values](france/files.csv), but both ZIP links returned 404 to HEAD requests. The Gallica observations used HTTP. |
| [Scotland, Australia and New Zealand](ocean/results.csv) | Scotland's catalogue ZIP contains [103 member CRCs](ocean/files.csv). The Victoria identifiers include the Git blob header. |
| [Archival collections](archives/results.csv) | Five Turks and Caicos manifests describe 1,911 canvases. The [Archive package](archives/files.csv) for a South Atlantic book has public metadata and restricted content. |
| [Statistics and cultural data](stats/results.csv) | Spain returned 10,000 series descriptions on the first page. Italy returned 5,105 dataflow descriptions. Underlying observations fall outside the measurement. |

Of the 33 live measurements, 19 cover files or packages and 14 cover responses or individual catalogue records. We exclude the latter from cumulative size coverage. We also exclude projections. Four [additional measurements](additional.csv) include three rounded publisher figures and [371 original PDFs](originals.csv) with MD5 and SHA-1 values from one Internet Archive item.

Across 2,838 leads, size coverage rose from 203 to 221 and checksum evidence from 112 to 121. The checksum count includes archive member CRCs, Git identifiers and publisher fields. The algorithm and scope determine what a reader can check. No total across the rows represents the size of the world's collections.

## Transfer estimates

For five metadata queries we divided the decoded response bytes by the number of records returned and multiplied by the total the source reported. Decimal TB equals bytes divided by one trillion. These scenarios assume that subsequent pages resemble the sample, including the response envelope.

| ID | Sample | Reported total | Estimated TB of responses |
| --- | ---: | ---: | ---: |
| 31 · Library of Congress collections | 5 | 120 | 0.000004355136 |
| 237 · Gallica manuscripts | 100 | 166,028 | 0.000228763340 |
| 355 · NDL identifiers for one day | 200 | 1,551 | 0.000000602036 |
| 1203 · Gallica Guadeloupe | 100 | 2,259 | 0.000004760278 |
| 1941 · DigitalNZ | 500 | 37,091,314 | 0.157388830870 |

The [five DigitalNZ pages](ocean/samples.csv) came from the first hundred pages. Each other sample covers one page. The projections exclude images, books and other linked files. Actual page sizes, pagination limits and permissions can change the transfer.

## Who holds the material?

We revisited the 460 leads previously classified as related. The [attribution register](attribution.tsv) retains the original owner and title alongside the new evidence. Seven provisional matches cover the named collection, 60 cover narrower material and 15 propose a correction. The remaining 378 still need evidence. The follow-up field suggests where to look next.

For example, the [NewspaperSG FAQ](https://eresources.nlb.gov.sg/newspapers/FAQ) identifies the National Library Board's service. The original lead named the National Archives of Singapore. The [Amsterdam finding aid](https://archief.amsterdam/archives/pdf/30565.ead.pdf) places the KNSM archive at Stadsarchief Amsterdam. Keep the original leads until someone has checked the proposed changes.

We ran two new searches for each lead and compared earlier excerpts. DeepSeek proposed matches and reviewed the claims in separate passes. We required a literal phrase in the cited result, checked scope and set aside uncertain claims. These passes share a model and can repeat the same error. Reopen the linked evidence before changing an attribution. The offline checks validate the tables and arithmetic.

## Repeat the work

Run the [report](report.py) from the repository root with Python 3.12. The first command checks the saved tables. The remaining commands produce a single CSV containing every survey. Use new filenames.

```sh
python census/research/access/report.py
python census/research/scale/export.py scale.csv
python census/research/inventories/report.py scale.csv inventories.csv
python census/research/access/report.py inventories.csv alexandria.csv
```

Filter the export by `tested_status` for the 46 routes and `attribution_result` for the 460 mismatches. The `tested_scenario_tb` field holds projections. See `tested_size_scope` before interpreting a measured figure. A blank means the pass supplied no value.

For a live measurement run the relevant group's `reproduce.py` with Requests installed in a fresh directory. The scripts write tables and some cache responses. Use [extras.py](extras.py) to export every Sanborn key and the Archive PDF list. The Sanborn manifest takes about 130 MB. The SHA-256 of the observed manifest was `89385940e932476f6ede2960060a4f5fc6499364d12c2679302724bc896bfb94`. The sorted CSV produced by the reader had SHA-256 `cbce0ef85d12f3101959cf5abc60b7d4acad2eb255153fcb9b506e0ba64804aa`. Preserve later observations separately.
