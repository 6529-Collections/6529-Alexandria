# How large is a catalogue record?

On 29 December 2026 we read 375 public metadata records from three institutions. We measured the bytes needed to keep the returned fields in a common format. The figures exclude images, scans, audio, video and the institutions’ internal records. A catalogue of a million works can fit into a much smaller transfer than the digital works themselves.

| Source | Selection | Records | JSONL bytes | Mean bytes per record | Range of observed group means |
| --- | --- | ---: | ---: | ---: | ---: |
| [Open Library](https://openlibrary.org/dev/docs/api/books) | First 30 editions of each of four works | 120 | 98,976 | 824.8 | 732.2 to 937.9 |
| [Cleveland Museum of Art](https://openaccess-api.clevelandart.org/) | Five groups of 50 artworks, starting at offsets 0, 15,000, 30,000, 45,000 and 60,000 | 250 | 2,293,287 | 9,173.148 | 3,945.8 to 25,084.14 |
| [Victoria and Albert Museum](https://api.vam.ac.uk/docs) | Five consecutive textile design records retrieved individually | 5 | 14,570 | 2,914 | 2,914 to 2,914 |

The [measurement table](calibration.csv) identifies the URLs and local SHA-256 digests of 14 groups. To repeat the check from this directory, run the [reader](measure.py) with Python 3.11 or later and write to a new file.

```sh
python measure.py > new.csv
```

For each request, we keep all fields of the returned edition or object record, omit the API envelope and preserve record order. We sort keys, keep Unicode characters, omit optional spaces and append LF after each object. The digest covers exactly those UTF-8 JSON Lines bytes. It identifies our serialization. A provider checksum of the original HTTP response would cover different bytes. Live APIs can change their data and order.

## Planning a metadata transfer

Multiply a count of comparable catalogue entries by an observed byte rate, then divide by one trillion to obtain decimal TB. One million museum entries would occupy 0.002914 TB at the V&A sample rate or about 0.025084 TB at the highest Cleveland batch rate. The pooled museum rate is 2,307,857 bytes divided by 255 records, about 9,050 bytes per entry. One million Open Library editions at the sample mean would occupy 0.0008248 TB.

These are sensitivity scenarios. The books come from only four frequently published works. Cleveland’s first group contains much longer records than its other groups. The V&A group covers adjacent records of a single type. Neither the extremes nor the pooled mean establish statistical bounds. A count of books, pages, digitizations or files cannot stand in for the number of catalogue entries without a documented mapping. Before budgeting, draw a sample across the target institution’s own record types, periods and languages, then measure the proposed export and compression format.
