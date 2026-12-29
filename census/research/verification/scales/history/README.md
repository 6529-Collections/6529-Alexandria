# Four Commons categories against the 2017 Internet Archive record

On 29 December 2026 we compared 82 distinct SHA-1 values supplied by Wikimedia Commons with the initial Internet Archive commitment in [Bitcoin block 465751](https://blockstream.info/block/000000000000000001cf05ac56d8fa6d72b0c97ad2b78e109655011b9c6700fa) dated 10 May 2017. None appeared among the first 554,319,993 entries. The [summary](summary.csv) reports the distinct values checked in each group.

| Lead | Commons category | Direct file members | SHA-1 matches in the initial commitment |
| ---: | --- | ---: | ---: |
| 531 | [Antarctica](https://commons.wikimedia.org/wiki/Category:Antarctica) | 7 | 0 |
| 925 | [Christmas Island](https://commons.wikimedia.org/wiki/Category:Christmas_Island) | 42 | 0 |
| 1840 | [History of Mozambique](https://commons.wikimedia.org/wiki/Category:History_of_Mozambique) | 25 | 0 |
| 2023 | [Pitcairn Islands](https://commons.wikimedia.org/wiki/Category:Pitcairn_Islands) | 8 | 0 |

We selected four leads with complete, small public responses to the Commons category query. Each response covered direct file members and their then-current versions. Subcategories and previous versions fall outside the selection. The [input table](files.csv) preserves the page IDs, byte lengths and SHA-1 values returned by the API. Their reported lengths total 151,604,711 bytes. We read the catalogue metadata only.

A file or revision can postdate the commitment. An archived copy can also use a different encoding. These observations cannot establish how much of the collection the Internet Archive holds today, whether it held earlier versions or how many files elsewhere need preservation. Do not generalize the result to Commons or to any of the four places.

## Repeat the comparison

Obtain the [original journal](https://archive.org/download/opentimestamp-internetarchive-dataset/initial-ia-timestamp-calendar/journal) and follow the [historical reconstruction](https://github.com/6529-Collections/alexandria/tree/main/historical/2017) to verify the commitment separately. With Python 3.11 or later, run the [reader](scan.py) from this directory. Replace JOURNAL with the path to that file.

```sh
python scan.py JOURNAL
```

The reader checks 20-byte entries in one pass. It includes the later 241,421 entries only in the SHA-256 check of the full journal. As a positive control it recovered the Detroit thumbnail from Tito Jankowski’s example at zero-based position 56,630,749. The control contributes nothing to the table counts.
