# Public statistics and legal publications

The [evidence table](gov.csv) records 26 candidate IDs checked on 29 December 2026 UTC. Each row names the measured object and the counting unit. Decimal TB equals bytes divided by 10¹². A PDF measures one publication. It tells us nothing about the size of a government's entire collection or the tables behind a report.

## Publisher metadata

The [resource manifest](gov-resources.csv) preserves 729 positive byte counts and 346 catalogue hash values. The links point to public catalogue resources. The survey read metadata only for these entries. Values can change, and a catalogue can describe several versions or formats of the same data.

| Catalogue | Datasets | Resources with size / listed | Bytes with reported size | Publisher hash fields among sized resources |
| --- | ---: | ---: | ---: | --- |
| [Munich transport](https://opendata.muenchen.de/api/3/action/package_search?fq=groups:tran&rows=500) | 64 | 145 / 226 | 339,671,700 | 137 unspecified |
| [Zürich mobility](https://data.stadt-zuerich.ch/api/3/action/package_search?fq=groups:mobilitat&rows=500) | 105 | 523 / 998 | 111,578,863,957 | 148 unspecified |
| [Luxembourg STATEC](https://data.public.lu/api/1/datasets/?organization=56f3c3390d6ceb1b0b4030e8&page_size=100) | 260 | 61 / 3,319 | 3,469,795,880 | 30 MD5 and 31 SHA-1 |

The two city catalogues return a hash field without an algorithm label. A 32-character value alone does not establish its algorithm. Luxembourg labels both algorithms explicitly. The survey did not recompute any catalogue checksum. Missing and zero sizes were excluded. The sums cover the listed subset only.

The French legal publisher DILA lists global archives and later updates separately. HTTP HEAD supplied compressed byte lengths for the 8 November 2026 [JORF](https://echanges.dila.gouv.fr/OPENDATA/JORF/) and [CASS](https://echanges.dila.gouv.fr/OPENDATA/CASS/) releases. IDs 382 and 2693 refer to the same JORF file. Count it once. No archive content was retrieved. No ETag was used as a checksum.

## Local measurements

Each of 20 public PDF samples has a local SHA-256 over the entire downloaded file. The Bangladesh yearbook also returned a storage service Content-MD5 header, recorded separately in base64. We downloaded that file again and reproduced both the storage MD5 and our SHA-256. A local hash only identifies the observed bytes. It does not establish publisher endorsement, previous existence, or a complete collection inventory.

## Repeat the survey

Use Python 3.12 with requests installed in a fresh directory containing the scripts and probe.json. Run the commands together on the same UTC day. Live URLs can change or disappear. Every run replaces the output files in the working directory. Inspect download failures and confirm the listed editions before adopting new measurements.

```
python collect.py
python lu.py
python read.py
python assemble.py
python check.py
```

The two catalogue collectors save temporary JSON responses. The PDF reader checks the file signature, rejects encoded bodies and limits each file to 32 MB. The assembler reads the two DILA archive headers, then writes the two CSV files. The final check reconciles the catalogue totals and checks decimal conversions and checksum formats. Keep raw catalogue responses local.
