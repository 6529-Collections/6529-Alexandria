# What a public inventory tells us

The [December 2026 GBIF listing](https://gbif-open-data-us-east-1.s3.amazonaws.com/?list-type=2&prefix=occurrence%2F2026-12-01%2F) contains 10,140 objects totaling 274,638,392,916 bytes. On 29 December 2026 we asked S3 for each object's headers. Every length agreed with the listing and every object had a CRC64NVME value. We collected that evidence without transferring the 0.275 TB of object data.

That distinction matters for Alexandria. A publisher's inventory lets us record what the publisher reported and budget a transfer. A storage CRC helps check a transfer. To publish our own SHA-256 of the underlying bytes, we still need to read those bytes or ask the custodian to do so. A receipt for the inventory alone covers the inventory.

## Evidence by source

We examined 59 leads. Of these, 47 have an observation within the requested scope and 12 have a related release or sample only. The 47 include 42 size figures and 29 leads with checksum evidence. Across all 2,838 leads this brings [previous coverage](../scale/README.md) from 185 to 203 leads with sizes and from 96 to 112 with checksum evidence. A single sample qualifies only for its stated scope.

| Inventory | What we read | Checksums and limits |
| --- | --- | --- |
| [Public S3 prefixes](buckets/README.md) | 233,430 objects across ten prefixes, including two listings capped at 100,000 keys | [26,024 full-object CRCs](buckets/headers.csv) across four complete prefixes. We excluded ETags and composite checksums. |
| [Research releases](repositories/inventory.csv) | 13 releases including an Australian parliamentary speech project and a Haitian newspaper deposit | [15,585 SHA-256 and 283 MD5 values](repositories/files.csv). The speech project supplies XML files. Its manifest leaves the proposed Trove attribution open. |
| [Web and Wikimedia dumps](dumps/inventory.csv) | Five mirrored Wikimedia projects cover 5,441 file names totaling 6,165,054,945,726 bytes across alternate encodings and overlapping material | [Manifest](dumps/manifest.csv). We downloaded seven compressed Common Crawl path lists and reproduced their SHA-256 values. The listed crawl files remain unchecked. |
| [Geospatial catalogues](stac/inventory.csv) | NASA's Common Metadata Repository supplied distribution sizes for 1,883 granules totaling 253,230,975,301 bytes | [879 SHA-256 and 1,004 MD5 values](stac/granules.csv). The provider and time interval matter. |
| [Libraries and museums](libraries/inventory.csv) | Four Smithsonian prefixes yielded 60,509 nonempty objects. Europeana supplied lengths for 45 metadata ZIPs. | [42 MD5 values](libraries/packages.csv). We excluded three short values. XML and TTL can describe the same objects. |
| [Government catalogues](ckan/inventory.csv) | Five national catalogue queries and three German archival XML samples | [Two labelled MD5s and three values without an algorithm](ckan/digests.csv). The Bundesarchiv samples overlap in scope. |
| [OpenStreetMap](osm/inventory.csv) | Three weekly planet snapshots. The latest of the three measures 96,568,245,666 bytes. | [Whole-file MD5s and piece counts](osm/snapshots.csv). The local SHA-256 identifies the piece list in each torrent. |

Across all seven tables, 49,434 entries have at least one reported checksum field. We count a file with both MD5 and SHA-1 once within a lead. This count includes related releases and fields with an unspecified algorithm. It measures evidence rows. The same material can appear under several IDs or in successive releases.

## The 1,190 outstanding leads

We ran two new searches per lead on 29 December 2026, one using local names and one looking for an inventory or access method. We also consulted earlier excerpts. DeepSeek proposed matches and reviewed them in separate passes. We required a literal phrase from the cited search result and checked the proposed custodian and scope again. [The search table](search.tsv) preserves links and descriptions. These matches remain provisional. A search result can change, and repeated reviews by one model can share an error.

| Search result | IDs | Next check |
| --- | ---: | --- |
| Collection | 180 | Verify the version and access conditions at the cited source. |
| Subset | 139 | Establish which units the named subset covers. |
| Related | 460 | Resolve the custodian, geography or collection mismatch. |
| Open | 411 | Find an authoritative source or document a correction to the lead. |

Among the 319 provisional matches, 30 point to APIs, 14 to bulk access and two to inventories. Check each route before planning a transfer. A catalogue API can return descriptions without any media.

The direct measurements and search results answer different questions. For ID 2201, the [Norwegian Polar Institute catalogue](https://api.npolar.no/dataset/?q=jan%20mayen&format=json&limit=50) supplied five Jan Mayen map datasets. That resolves a narrower scope beyond the search results. Historical documents remain open. For ID 2231, a San Marino title in a Pisa catalogue leaves the geographic attribution uncertain.

## Reproduce the survey

Run these offline checks from the repository root with Python 3.12. The [report](report.py) checks the prior IDs, reconciles file rows and sizes, validates digest formats and computes cumulative coverage. The optional export joins the two surveys. Choose unused filenames.

```sh
python census/research/inventories/report.py
python census/research/scale/export.py previous.csv
python census/research/inventories/report.py previous.csv census.csv
```

In the export, `search_` fields cover only the 1,190 leads. The `inventory_` fields describe direct observations. Use `inventory_relation` to exclude related samples. The original columns preserve earlier findings. Blank cells mean unknown or outside the pass. Zero checksum counts mean the specified check found no qualifying values. Divide bytes by 10¹² for decimal TB. Never sum sizes across overlapping leads.

To repeat a live observation, copy the group's `reproduce.py` to a fresh directory and run it there with Python 3.12 and Requests installed. The S3 reader makes over 26,000 header requests. The scripts write new tables and some cache responses. Expect live sources to change. Keep new observations separate from the dated files.
