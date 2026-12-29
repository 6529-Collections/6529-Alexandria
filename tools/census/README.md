# Tito Jankowski’s Internet Archive census

Tito wrote [sha256-census](https://github.com/titojankowski/sha256-census/tree/84fe096853876268404dd9ed849aee01600cf7a9) to run where an archive keeps its files. His [script](hash_items.py) and [ten tests](test_hash_items.py) are identical to the files he published. His [public domain dedication](LICENSE) accompanies both. The [builder](../build_list.py) takes the output of that script and writes a draft in the format of his three Prelinger lists.

## Start with the demonstration

```sh
uv run --locked python tools/demo.py
```

The demonstration creates three small files in a temporary directory. It runs Tito’s script twice, checks that the second run resumes without adding rows, then builds a list with two distinct fingerprints. It also reverses the published pairs from each Prelinger list and reproduces all three lists byte for byte.

## Read a collection

Use a trusted local copy of Internet Archive item directories with the archive’s permission. Each directory needs the matching item metadata and files XML. Run from the repository root. Replace `ITEM` with an item directory. Use a fresh output name in a writable directory outside the collection.

```sh
python tools/census/hash_items.py run.tsv ITEM --mediatype movies --check --no-names
uv run --locked python tools/build_list.py "Example" draft.tsv run.tsv
```

The first command writes a row per eligible file. The default limit is 50 MB/s per process. The script compares the SHA-1 it reads with the archive’s value when you supply `--check`. The date comes from the source metadata. The `--no-names` option omits the item and filename from the result. The companion files can still identify items. Keep them local.

Use the same command and inputs to resume an interrupted read. Keep the output, `.done` and `.problems` files together. The script can truncate the output to its last checkpoint. Never give it an existing list or reuse a run name for a different collection. Resolve problems with a fresh run and retain the original log.

The builder requires an empty problems file for each input. It accepts several completed runs after the output argument, sorts the rows, collapses duplicates and refuses to overwrite an existing draft. It cannot detect a directory that nobody supplied, a missing catalogue entry or a file the script skipped. Reconcile coverage [before publication](../../docs/publication.md).

Tito’s original suite uses Unix filenames and process signals. The Linux workflow runs it unchanged. The demonstration and record checks also run on Windows.
