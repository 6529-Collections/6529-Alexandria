# Ten terabytes in three satellite catalogues

On 29 December 2026 we retrieved 5,362,308 bytes of CSV files describing 10,015,003,682,298 bytes of satellite products. We checked all three catalogue files against the SHA-256 values published by Copernicus. We read no imagery. This distinction determines what Alexandria can claim after a small transfer.

The [Copernicus Data Space Ecosystem’s 2025 report](https://dataspace.copernicus.eu/news/2026-9-24-copernicus-data-space-ecosystem-cdse-releases-annual-report-2025) describes roughly 91 PB online and more than 120 million Sentinel products. We selected one catalogue day, 1 June 2026, and one platform per mission. The table gives the size of those selections. Mission totals and the number of distinct underlying files remain unknown here.

| Catalogue | Product rows | Reported product bytes | Decimal TB, rounded | CSV bytes |
| --- | ---: | ---: | ---: | ---: |
| [Sentinel-1A](https://api.csv.dataspace.copernicus.eu/odata/v1/Csvs%28164c2fa8-f965-435d-86d2-db039fd04b1c%29/$value) | 2,993 | 6,142,523,207,614 | 6.143 | 1,414,326 |
| [Sentinel-2A](https://api.csv.dataspace.copernicus.eu/odata/v1/Csvs%28f02ccb14-b81f-42d2-9b7a-7ef069fbb134%29/$value) | 5,402 | 3,140,787,313,040 | 3.141 | 2,410,135 |
| [Sentinel-3A](https://api.csv.dataspace.copernicus.eu/odata/v1/Csvs%28d85dead8-3eac-46ee-9611-7e98fc8a2da4%29/$value) | 2,921 | 731,693,161,644 | 0.732 | 1,537,847 |

Each UUID was unique within its catalogue. All 11,316 rows had an S3 path and a 32-digit hexadecimal value labelled MD5. The provider describes these as product checksums. One product can contain several objects. An object with the same name in another archive can have different packaging. The MD5 values can help locate candidates for comparison. They cannot supply a SHA-256 fingerprint of an individual object.

## Repeat the measurement

Run the [catalogue check](copernicus.py) with Python 3.11 or later. It retrieves the three CSV files, checks the recorded SHA-256 values and reports the row counts and byte totals.

Use the [CSV Catalogue API](https://documentation.dataspace.copernicus.eu/APIs/CSVCatalogueAPI.html) to query the [daily index](https://api.csv.dataspace.copernicus.eu/odata/v1/Csvs?$filter=ContentDate%20eq%202026-06-01%20and%20attributes/platform_id%20eq%20%27A%27). Select the names beginning with S1A, S2A and S3A. For each file, compare the SHA-256 of the downloaded bytes with the provider’s sha256_hash. Parse the semicolon-separated rows by column name, count distinct id values and sum contentlength as integers. Copernicus can regenerate a catalogue. Keep a changed version as a separate observation.

| Platform | SHA-256 of the CSV we read |
| --- | --- |
| S1A | `0ed6cba8d2c3b02a91d2c7c7b088f70e8dd5ce008e5a3641ab7297c5519d1cf3` |
| S2A | `7934647b274757f2c862e8a1cd4175b14d2f6bc03f6ad9533c47b204e1cf8912` |
| S3A | `ff4bcb962f29a74380b89fffe115e4e20f04783a4e88c1eeda53c557466995b9` |

## Test the cost of reading beside the archive

Ask a custodian to choose a worker near the [Copernicus object store](https://documentation.dataspace.copernicus.eu/APIs/S3.html). Sort each catalogue by contentlength and then UUID. Take the first, middle and last rows of each. For these nine products, record the exact object keys and versions, stream the stored bytes through SHA-256 and return a signed list. Report missing versions and changes during the read. Measure requests, local bytes read, bytes crossing the provider boundary, elapsed time and fees. This size test cannot estimate archive-wide coverage. Search the Internet Archive for the same identifiers and count exact byte matches separately from catalogue hits.

For a custodian using Amazon S3, first ask for existing full-object SHA-256 values and version IDs. [S3 Inventory](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-inventory.html) can identify the checksum algorithm. That field alone supplies no digest. An ETag can depend on how the object was uploaded and encrypted. Where full-object values are missing, the custodian can evaluate [S3 Batch Operations Compute checksum](https://docs.aws.amazon.com/AmazonS3/latest/userguide/batch-ops-compute-checksums.html), request full-object SHA-256 and retain its completion report, including failures. Keep composite checksums separate. Confirm pricing and permissions before a job. Copernicus supports the S3 access protocol. Availability of Amazon’s batch service there remains unverified.
