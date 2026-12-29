# Hash a directory at the archive

A custodian can use [this Python tool](hash_local.py) to count identical files in a frozen directory without sending the files or their names anywhere. For Internet Archive item directories, [Tito Jankowski’s census](../../../tools/census/README.md) also checks the archive’s own records. This pilot works on ordinary directories and preserves duplicate counts. Its output format differs from Tito’s published pairs.

## Try a small selection

Use Python 3.11 or later on a trusted read-only snapshot. From the repository root, choose a new output path outside the selected directory. The destination filesystem needs hard links and enough temporary space for a SQLite table of distinct digests and the finished file.

```sh
python census/tools/custodian/hash_local.py evidence/lists sample.tsv --workers 4
python census/tools/custodian/test_local.py
```

With the three lists in this repository the result covers 1,174,632 bytes and three distinct fingerprints. The SHA-256 of the TSV is `2edfaf9149520007bab4ea7f831d7330d8c5b7bd8e4cee79e30b26ad3a5bf6ea`. This run hashes the lists themselves. To fingerprint the media, a custodian needs access to the media bytes.

Each row contains a lowercase SHA-256 of the complete file, decimal byte length and number of occurrences. Fields use tabs and each row ends with LF. The file has no header. Rows sort by digest and then numeric size. Each regular directory entry counts once, including hard links. The JSON summary records counts, bytes, workers, elapsed seconds and the inventory digest.

Workers stream files with a bounded queue. Links, reparse points, special files, detected file changes, empty selections and read failures stop the run. The final output appears only after all rows have been written. Metadata checks cannot guarantee a consistent view of a changing tree. Use a stable snapshot without nested mounts. Keep error output at the archive because a filesystem error can include a path. A known digest can reveal the presence of a sensitive file. Obtain approval before releasing even the inventory.

## A local comparison

On 29 December 2026 we used the [2017 mirror](../../../historical/2017/README.md) to compare workers. The selection included the database directory on one volume, with LevelDB files whose numeric stems were not divisible by three and the database control files. We excluded the journal and the rest of the database. The four-worker run preceded the single-worker run. Both used the same host and storage. Cache state was uncontrolled.

| CPU workers | Files | Source bytes | Elapsed seconds | Decimal GB/s |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 25,994 | 50,747,126,764 | 15.98 | 3.18 |
| 1 | 25,994 | 50,747,126,764 | 48.26 | 1.05 |

Both runs produced 25,993 distinct rows and TSV SHA-256 `f59225309237f5a98b972f2f4baa01c3279472e50d85f7294fa1f6e6af347b5f`. The digest, size and multiplicity of every row agreed with the independent mirror audit. These are two observations on one machine. We have no GPU measurement. Repeat with controlled cache conditions, a read-only throughput comparison and different object sizes before estimating a service rate.

This prototype starts over after interruption. A larger release needs resumable shards, a custodian review screen, independently checked GPU output and a signed account of the selection, permissions, exclusions and failures. Keep the inventory and that account together.
