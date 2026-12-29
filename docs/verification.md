# Repeat Tito Jankowski’s checks

Use [uv](https://docs.astral.sh/uv/) with Python 3.11 or later from the repository root. The locked environment contains the signature, Bitcoin and OpenTimestamps libraries. The first command installs them. The remaining commands in this block work offline.

```sh
uv sync --locked
uv run --locked --offline python tools/inventory.py
uv run --locked --offline python tools/verify.py
uv run --locked --offline python tools/test_record.py
uv run --locked --offline python tools/demo.py
```

[SHA256SUMS](../SHA256SUMS) lists the exact bytes of the evidence and Tito’s census source, tests and license. Compare this file with a copy from a revision you trust. A checksum stored beside a file cannot authenticate the repository that supplies both.

The default run checks three complete film lists. It checks timestamp evidence for eight more digests. It reads the Bitcoin headers saved with the [record](../evidence/index.json). The demonstration reproduces list bytes from published pairs. It performs a fresh census only on three synthetic files.

## Check the 2017 Internet Archive record

The [recovery test](../historical/2017/README.md) compares 11,076 distinct SHA-1 values from Tito’s three film lists with the initial OpenTimestamps commitment. Run these checks after the setup above.

```sh
uv run --locked --offline python historical/2017/verify.py
uv run --locked --offline python historical/2017/bundle.py
uv run --locked --offline python historical/2017/test_recovery.py
```

The first command checks three thumbnail proofs. The second checks all 6,426 matches against the saved header for Bitcoin block 465751. The third runs the regression tests. The 2017 commitment covers the older SHA-1 values. The SHA-256 fingerprints in Tito’s lists have their own dates.

## Compare independent sources

```sh
uv run --locked python tools/verify.py --published --example
uv run --locked python tools/verify.py --headers
```

The first command downloads the four public text lists from ArDrive and the Detroit thumbnail from the Internet Archive. It checks the three mirrors byte for byte, then checks the list digests, roots, signatures and timestamp evidence. Expect 78,240 Gutenberg rows and a Detroit match in Lost Landscapes. A failed request leaves the corresponding comparison open.

The second command sends nine heights to [Blockstream](https://blockstream.info/) and [mempool.space](https://mempool.space/). Both must return the recorded block hashes. To avoid reliance on those services, compare the heights and hashes in the index with a Bitcoin node you operate. The reader does not validate the full chain or check an Arweave bundle’s inclusion. [Tito’s original reader](https://alexandria-progress.netlify.app/check.py) includes a separate online Arweave check.

## Check your own file

Replace `FILE` with a local path. Only the local program reads it. To include a saved copy of Gutenberg, add `--gutenberg` followed by its path.

```sh
uv run --locked --offline python tools/verify.py --find FILE
```

A match prints the collection and returns zero. A miss returns one and prints the limits of the search. A check failure also returns a nonzero status and reports the error. A different scan, crop or encoding changes the fingerprint. A match cannot establish the author, the subject’s identity, the truth of a caption or the source of the file.

## Preserve a copy

Keep the index, lists, receipts, headers, inventory and software together with the Git revision. Save the [Gutenberg list](https://ardrive.net/lRjS5W2E-yG89qFoDJn5N_-1K5dOPkqK83kVqlf8GSo) separately. The other seven URLs point to catalogue data. A custodian who retrieves those files can compare each complete file’s SHA-256 to the corresponding digest before recording the copy.

For a discrepancy, preserve both versions and [report the evidence](../CONTRIBUTING.md). Never edit an older receipt to describe a later result.
