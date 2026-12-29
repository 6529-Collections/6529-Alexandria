# From a collected work to the historical record

A collector opens a Meme Card years after the original exhibition. The artist’s name and the token still attract attention. A bare transaction hash tells that collector little. The proposed publication unit is an edition with a work of art people want to keep, an onchain account of what it records and evidence anyone can check.

The design below needs contract review and a rehearsal. It changes no existing contract, artwork, token or Museum record. An edition can have several works, and several editions can cite the same collection. Give each relationship a type and a source so that funding an archive, depicting it and verifying it remain distinct acts.

## Choose the artwork with the artist

| Collection or protocol | Proposed role | Decision before using it |
| --- | --- | --- |
| [The Memes](https://6529.io/the-memes/593) | A card introduces the project, funds a stated scope and leads collectors to subsequent results. | For a future card, agree on the evidence pointer before mint. For #593, add a separate, attributable public statement. Keep its original metadata intact. |
| [NextGen](https://github.com/6529-Collections/6529-nextgen) | A generative collection can make the structure of an archive visible. | Record the input snapshot, algorithm, seed rule and exact mapping from token to data. Check the available contract fields and licensing with the artist. |
| [6529 Stream](https://github.com/6529-Collections/6529-stream) | A master work can mark an annual release or a recovered historical record. Stream Editions can place related copies in many hands. | Inspect what freezes at mint and finalization. Put the stable reference in the work before the relevant freeze. Resolve each edition back to the master and the same release. |
| [6529 Provenance](https://github.com/6529-Collections/6529-provenance) | Attribute a statement to its publisher, relate the work to the collection and follow later corrections. | Confirm subject identifiers, registry authority, record format, release discovery and availability. A separate registry does not automatically give a token a link back to it. |

One artwork can carry a reference to many files. Minting one token per row would impose costs on both readers and artists. Select the artistic occasion on its merits. An archive can contribute and a reader can verify a record without buying a token.

## Two paths from the token

**Future works.** Before mint, choose an immutable onchain reference that the token itself exposes, or a reference in its fixed, recoverable metadata. Identify the registry, release ID and format version. A funded project can preassign a stable series ID and append completed releases later. Never invent a digest for a future list. If the work cannot expose that reference, document the discovery dependency and use the existing-token path.

**Existing works.** For Card #593, propose an authorized Museum or artist statement keyed to Ethereum chain ID 1, [The Memes contract](https://etherscan.io/address/0x33fd426905f149f8376e227d0c9d3340aad17af1) and token ID 593. A proposed registry event indexes the source contract and token ID for a search from public chain history. Specify the event signature, log search range, recognized publishers and how a reader can authenticate each. Preserve a reverse index and discovery instructions with the artwork’s catalogue entry and in multiple independent libraries. An arbitrary third party can assert a relationship. Show the signer and the evidence of their authority.

A registry pointing at an existing card is only half the route. Test whether a stranger can discover that registry from the token and public chain data. If the test needs a directory, an unpublished address or a specific indexer, report that limitation. A companion Stream work can carry the missing information. It cannot change what the older card itself exposes.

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

Give a reviewer only the chain, contract and token ID. Assume the artist, 6529, GitHub, the original archive, hosted search and the preferred storage gateway are unavailable. Use a clean machine and ordinary public chain access. Keep the verifier and addresses out of the reviewer’s initial materials.

1. Discover the series, publisher and release from the token. Explain why the publisher is relevant. Follow a correction and recover the earlier version.
2. Recover the title, scope, dates and checking instructions. Record which fields remain readable when all remote files are withheld.
3. Retrieve the package from an independent copy. Reconstruct the inventory, verify each digest and run a second implementation on a test vector.
4. Check an actual file and its earliest evidence. Repeat with a changed byte, wrong receipt, unavailable mirror and an unrecognized publisher. The reader must identify each failure without making a false claim about the file.
5. Publish the reviewer’s starting information, external dependencies, cost, time and unresolved steps. Repeat after changing storage providers and at each annual release.

Start with the [Detroit example](../../historical/2017/README.md). Today a reader who already has this repository can check a proof. The unassisted route from the token remains an open engineering and curatorial task.
