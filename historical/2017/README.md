# Three frames in two records

Tito Jankowski’s 2026 Prelinger trials give us one way to ask how far back a file can be traced. His *Lost Landscapes* example is a 7,183-byte thumbnail from Detroit. We found its SHA-1 in the calendar that Peter Todd and the OpenTimestamps team made in 2017. We also recovered a proof for one thumbnail each from Coronet Films and Commercials.

All three paths lead to [the same Bitcoin transaction](https://mempool.space/tx/8465d34ede9e3387cfd7aacae880cfc86a5bdc603d8822e3b0e7c1369f8acfa8) in [block 465751](https://blockstream.info/block/000000000000000001cf05ac56d8fa6d72b0c97ad2b78e109655011b9c6700fa). Its header time is 10 May 2017 at 12:47:41 UTC. The examples were selected for repeatability. They do not form a statistical sample.

| Thumbnail from the Internet Archive | Tito’s list | Detached proof | Journal position, counting from zero |
| --- | --- | --- | ---: |
| [Lost Landscapes of Detroit](https://archive.org/download/LostLandscapesOfDetroit2010/LostLandscapesOfDetroit2010.thumbs/LostLandscapesofDetroit2010_001740.jpg) | [Lost Landscapes](../../evidence/lists/lost-landscapes.tsv) | [Detroit](detroit.jpg.ots) | 56,630,749 |
| [Dating: Do’s and Don’ts](https://archive.org/download/DatingDo1949/DatingDo1949.thumbs/DatingDo1949_000001.jpg) | [Coronet Films](../../evidence/lists/coronet.tsv) | [Dating](dating.jpg.ots) | 10,740 |
| [Lucky Strike](https://archive.org/download/LuckyStr1948/LuckyStr1948.thumbs/LuckyStr1948_000001.jpg) | [Commercials](../../evidence/lists/commercials.tsv) | [Lucky Strike](lucky-strike.jpg.ots) | 23,382 |

## What the date tells us

The 2017 project used SHA-1 values that the Internet Archive supplied through its API. The Bitcoin transaction commits to a tree of those values. The proof links a digest to the time of a block. It does not name an archive item, establish where a file came from, date the film or establish an unbroken chain of custody.

Each thumbnail we retrieved matches both the older SHA-1 and the SHA-256 in Tito’s 2026 list. The later read supplies stronger identification for future checks. Its SHA-256 has its own date. Keep both dates when citing a file. A claim about a thumbnail covers only that thumbnail.

## Run the small check

From the repository root with [uv](https://docs.astral.sh/uv/), install the locked dependencies once. The offline reader checks each detached proof, the calendar root, transaction ID, output, path to the saved Bitcoin header and corresponding pair of fingerprints in Tito’s lists. It needs no image or database.

```sh
uv sync --locked
uv run --locked --offline python historical/2017/verify.py
uv run --locked --offline python historical/2017/test_recovery.py
```

For the full check of the three examples, retrieve each image from the Internet Archive. Compare both fingerprints, ask Blockstream and mempool.space for the hash at height 465751, download the raw block and recompute its transaction root. Run the [2026 reader](../../docs/verification.md) separately for the signatures and dates of Tito’s lists.

```sh
uv run --locked python historical/2017/verify.py --online
uv run --locked --offline python tools/verify.py
```

The offline check trusts the pinned block hash. The online check compares two public sources. Neither validates the complete Bitcoin chain. A reader with a node can compare the block at that height directly. The header time is a historical reference with limited precision.

## How the evidence survived

[Peter Todd’s account](https://petertodd.org/2017/carbon-dating-the-internet-archive-with-opentimestamps) describes about 750 million files and identifies omissions in the discovery process. His original search page was unavailable when we checked. [Todd identified a surviving backup](https://github.com/opentimestamps/opentimestamps.org/issues/44#issuecomment-4619535007). The [Archive’s README](https://archive.org/download/opentimestamp-internetarchive-dataset/README.txt) identifies it as the initial calendar.

The [2018 deposit](https://archive.org/details/opentimestamp-internetarchive-dataset) contains several versions of some files. We selected exactly the 39,045 paths under `initial-ia-timestamp-calendar/`, including 39,036 LevelDB tables and one journal. Their listed sizes total 87,329,190,541 bytes. The other paths include history and source code. Counting the whole deposit as a single live calendar overstates its size.

The journal contains 11,091,228,280 bytes. The [original reader](https://github.com/opentimestamps/opentimestamps-server/blob/7eb34fa94f740e47b41375eb725603fd058d4ecc/otsserver/calendar.py) uses 20-byte entries. This gives 554,561,414 positions. A position, a distinct digest and a named archive file are different units. The journal alone cannot reconcile that count to the reported number of files. It does not provide a complete inventory of the Wayback Machine.

## Two ways to reconstruct the proof

**Read the calendar.** We used the LevelDB manifest to locate table files for the requested keys. Start at the SHA-1 bytes. Decode the value as an OpenTimestamps count of attestations, those attestations, a count of operations and those operations. Each of these examples has one operation per step until the terminal Bitcoin attestation. Apply the operation, use the resulting bytes as the next key and preserve the operations in order. Serialize the result as a detached SHA-1 timestamp. The three exports here are 1,746 bytes each. Preserve the source database read-only. Some database clients create logs or compact tables when opening a database.

**Rebuild from the journal.** The [original importer](https://github.com/opentimestamps/opentimestamps-server/blob/7eb34fa94f740e47b41375eb725603fd058d4ecc/ia-import) pairs adjacent digests in order, duplicates the last one on odd levels and computes SHA-256 of each concatenated pair. The [reconstruction](rebuild.py) processes groups of 262,144 entries and retains the paths for the three positions above. It checks the resulting root against the commitment in the raw transaction. It derives the remaining path from the transaction bytes and the full block, then compares the resulting proofs byte for byte with the calendar exports. No LevelDB file is needed for this route.

Save the [original journal](https://archive.org/download/opentimestamp-internetarchive-dataset/initial-ia-timestamp-calendar/journal) and [raw Bitcoin block](https://blockstream.info/api/block/000000000000000001cf05ac56d8fa6d72b0c97ad2b78e109655011b9c6700fa/raw) as `journal` and `block.bin` outside the checkout. Substitute their local paths in the command. Allow more than 11.1 GB of disk space and time for a complete read. Two workers are the default.

```sh
uv run --locked --offline python historical/2017/rebuild.py journal block.bin
```

The calendar commitment is `06e8bdb05203208edaa96ca5112d1aedd0624465f9b5f7b35ec23d49220abd36`. The [header](465751.hex) contains the Bitcoin transaction root. Those are separate commitments.

## Audit a full mirror

Save the [Archive file metadata](https://archive.org/metadata/opentimestamp-internetarchive-dataset) as JSON. Give [the inventory tool](inventory.py) the metadata file and the directory holding `db/` and `journal`. For a split mirror, pass each root once. The tool requires exactly one copy of each expected path across the supplied roots. It ignores unrelated files.

```sh
uv run --locked --offline python historical/2017/inventory.py metadata.json calendar --output SHA256SUMS-2017
```

The reader pins the selected file listing as sorted UTF-8 lines containing the Archive SHA-1, a space, decimal byte length, a space, relative path and LF. It checks every file against that inventory before writing a fresh SHA-256 manifest. This check establishes agreement with the deposit. It cannot establish that the Archive collected every eligible file in 2017.

The [publication plan](../../docs/plan/publication.md) proposes an onchain path from the artwork to the evidence so the next recovery need not begin with a search through old issue comments.
