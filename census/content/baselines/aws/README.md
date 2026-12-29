# A census of the AWS Open Data Registry

On 29 December 2026 we read the 1,514 dataset files at [revision 4c094ab](https://github.com/awslabs/open-data-registry/tree/4c094ab96b312233c4d7691b3d2b77e2bdbcc3e2/datasets) of the AWS Open Data Registry. The [table](registry.tsv) contains one row per file. We read registry metadata only. We made no bucket requests.

| Registry scope | Entries | Entries naming S3 resources | S3 resource rows | Regions |
| --- | ---: | ---: | ---: | ---: |
| Entire revision | 1,514 | 1,512 | 7,614 | 19 |
| Excluding 23 entries marked deprecated | 1,491 | 1,490 | 7,584 | 19 |

The registry supplies leads for asking a custodian where a worker can run. Several records can describe the same bucket or different prefixes in it. The number of distinct objects, bytes, available checksums and exact matches at the Internet Archive remains unknown. A missing deprecation flag gives no guarantee of availability.

## Read the access fields

Each row links to the exact YAML source. We collapsed whitespace in titles and counted resource rows whose type was S3 Bucket. Regions are distinct within a row. The deprecated column is 1 for a true flag and 0 otherwise. The [registry field guide](https://github.com/awslabs/open-data-registry/blob/4c094ab96b312233c4d7691b3d2b77e2bdbcc3e2/README.md) describes the optional access fields.

Across the full revision, 5,831 S3 rows supplied a controlled access instruction. The requester pays field was true for 15 rows, false for 5,896 and absent for 1,703. The separate account requirement field was true for 2, false for 33 and absent for 7,579. For either flag, subtract the yes and no counts from s3_rows to get the unknown count. Conditions can overlap. Check current permissions, terms and fees with the custodian before planning a read.

## Reproduce the table

Run the [importer](import_registry.py) from this directory with [uv](https://docs.astral.sh/uv/). It downloads the pinned public GitHub archive and checks the paths and contents of all dataset files before writing a new table. Pass `--archive source.tar.gz` to read a saved archive instead.

```sh
uv run --script import_registry.py check.tsv
```

The UTF-8 table uses LF line endings. It contains 292,687 bytes and has SHA-256 `a0ddc40d937b45e93bbd8a965c3f24905ab567eec8653ec155f76e7b10910abb`.

The source repository carries the [Apache License 2.0](https://github.com/awslabs/open-data-registry/blob/4c094ab96b312233c4d7691b3d2b77e2bdbcc3e2/LICENSE). This extract keeps titles and selected facts, omits descriptions and aggregates access fields. Each underlying dataset has its own terms. Read the License field in its linked entry.
