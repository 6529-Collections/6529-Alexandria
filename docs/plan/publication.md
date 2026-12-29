# Each Alexandria card cites the work of the previous one

A collector opens Alexandria II in 2126. Under this proposal the card tells them what Tito Jankowski and the participating archives accomplished with Alexandria I. It leads them to the exact lists, what they cost to produce, what they missed and how to check them. Alexandria III would do the same for II. The proposal leaves [Card #593](../../editions/001.md) intact.

| Alexandria card | Record it carries | Work it can fund |
| --- | --- | --- |
| I, The Memes #593 | Titoâ€™s original proposal | The first agreed scope |
| II | The closing account for I, including the evidence and omissions | A separately agreed second scope |
| III and each successor | The completed work of the immediately preceding Alexandria card | The next agreed scope |

Count Alexandria cards in the series, regardless of how many other Meme Cards appear between them. Publish results when ready even if another card never mints. An archive can contribute and a reader can verify a record without buying a token.

## Bilateral anchoring on Bitcoin and Ethereum

1. **Bitcoin records the release.** Freeze the package and timestamp its manifest with OpenTimestamps. Verify the completed proof against a Bitcoin block. Anyone with the manifest and receipt can check this step without Ethereum.
2. **Ethereum publishes the account.** Store the exact manifest, its SHA-256, the funding card and the Bitcoin transaction, block and proof digest. A reader with Ethereum access can recover what the publisher claimed even if the archive disappears.
3. **Bitcoin records the Ethereum publication.** After finality, timestamp a statement identifying the release, Ethereum chain, registry, block, transaction, log and contents of the call. Return that second Bitcoin reference to Ethereum. Each date covers only the bytes committed by then.
4. **The next card carries the reference.** Put the preceding release ID and both chain references in the next cardâ€™s metadata before mint. Consider incorporating the locator into the work with the artist. Confirm the minted metadata and preserve its reference independently on Ethereum. Follow the funding card and its own citation to go back another generation.

The [reference implementation and rehearsal](../../publication/README.md) show the proposed bytes, contract, costs and checks. A transaction from one network cannot establish finality on the other. A lost copy of the files still needs another custodian. No mint, contract deployment or change to the original artwork forms part of the rehearsal.

## What a collector can follow

[The Memes contract](https://etherscan.io/address/0x33fd426905f149f8376e227d0c9d3340aad17af1) on Ethereum is the proposed home of the series. The [current core implementation](https://github.com/6529-Collections/6529-thememes/blob/ecd617fdc87f6b1b81391a93d96d25e9893d7434/mainnet/core/sources/contracts/ERC1155CreatorImplementation.sol) includes an administrator function for setting a token URI. A metadata link can change. Keep the original reference in the registry and preserve the registry address independently in the artwork, catalogue and libraries. If the link disappears, report which directory a reader needed to find it again.

For #593 the registry can identify releases funded by the original card. The original card cannot point forward to a newly created registry by itself. For later cards, the registry records both the citation to prior work and the new work each funds. We propose that Tito and the Museum agree on the closing account and publish how to recognize the authorized publisher before mint.

[NextGen](https://github.com/6529-Collections/6529-nextgen) and [Stream Editions](https://github.com/6529-Collections/6529-stream) can interpret the same releases in other artworks. [6529 Provenance](https://github.com/6529-Collections/6529-provenance) can record a curatorial statement. Each would cite the same release ID. None is required for the Alexandria sequence.

## Minimum onchain record

Propose a small, versioned, readable description alongside machine-readable fields. Price contract storage, log retrieval and the cost of reconstructing history before choosing a layout. Test that the minimum fields survive the loss of every offchain locator.

| Field group | Minimum information to retain onchain |
| --- | --- |
| Identity | Alexandria, release title and ID, schema version, artist, publishing address, chain ID, contract, token ID and relation to each work |
| Meaning | Custodian, collection, snapshot date, scope, excluded material, units, file count, hash algorithm and what the fingerprint covers |
| Integrity | Digest of the exact manifest bytes, list root and method where applicable, receipt digest, timestamp network and reference, and an identifier for the checking instructions |
| Recovery | Content identifiers for the complete package and format description, with a compact onchain explanation of how to decode and check them without a gateway URL |
| History | Previous release, additional witness, replacement or withdrawal, reason, responsible signer and relation to the funding edition |

Before accepting the design, calculate the encoded bytes and fees for Card #593, a multi-part annual list and an oversized exclusion statement. Publish the results. If a field cannot fit, state precisely what a reader loses without the external file. Test retrieval on a machine with no project-specific cache. A hash onchain cannot restore lost bytes.

## What a release must carry

- **Bitcoin.** Preserve the detached timestamp proof, the exact bytes or digest it starts from, the completed block height and instructions for verifying the header. Preserve earlier proofs separately.
- **Ethereum.** Publish the work relationship and minimum release metadata. Record the transaction, emitting address, block and finality evidence. Preserve the contract interface and instructions to read it directly.
- **6529 Chain.** Evaluate an independently readable publication and contribution record. Specify the operation, identifier, inclusion and finality checks before treating it as evidence. A submission alone establishes no result.
- **Independent storage.** Keep complete lists, receipts, manifests, source snapshots where permitted, compact indexes, verifier source, test vectors, dependencies, instructions and license terms. Retain the original byte format and a portable export. Use content-addressed copies and independent custodians in different institutions. Recheck availability and publish repair records.
- **Network Museum.** Present the art, its history, what the edition funded, what arrived, the omissions and how to check one file. Make the same evidence retrievable without the Museum interface.

Each network gets its own status. A later Ethereum record of a 2017 Bitcoin proof must identify both dates. Preserve the relationship between versions with a new signed statement. Keep the old release readable and explain whether a correction affects scope, attribution or bytes.

## The extinction test

Give a reviewer only the chain, contract and token ID. Assume the artist, 6529, GitHub, the original archive, hosted search and the preferred storage gateway are unavailable. Use a clean machine and ordinary public chain access. Keep the verifier and addresses out of the reviewerâ€™s initial materials.

1. Discover the series, publisher and release from the token. Explain why the publisher is relevant. Follow a correction and recover the earlier version.
2. Recover the title, scope, dates and checking instructions. Record which fields remain readable when all remote files are withheld.
3. Retrieve the package from an independent copy. Reconstruct the inventory, verify each digest and run a second implementation on a test vector.
4. Check an actual file and its earliest evidence. Repeat with a changed byte, wrong receipt, unavailable mirror and an unrecognized publisher. The reader must identify each failure without making a false claim about the file.
5. Publish the reviewerâ€™s starting information, external dependencies, cost, time and unresolved steps. Repeat after changing storage providers and at each annual release.

Start with the [Detroit example](../../historical/2017/README.md). Today a reader who already has this repository can check a proof. The unassisted route from the token remains an open engineering and curatorial task.
