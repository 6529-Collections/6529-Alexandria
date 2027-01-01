# A release between two Alexandria cards

This is a rehearsal for [Tito Jankowski’s Alexandria](../editions/001.md). It uses the bytes of his three Prelinger lists and synthetic chain records. No registry has been deployed by this work. The example makes no claim that the first card paid for those lists. The [publication proposal](../docs/plan/publication.md) explains the choice of artwork and what a collector needs to recover.

## Repeat the rehearsal

The rehearsal uses Python 3.11 or later, [uv](https://docs.astral.sh/uv/) and [Foundry](https://getfoundry.sh/) v1.7.1. Start in the repository root. The first run needs the locked dependencies and Solidity 0.8.37.

```sh
uv sync --locked
uv run --locked --offline python publication/test_record.py
uv run --locked --offline python publication/test_record.py --vectors
cd publication
forge test --gas-report
```

The [Python tests](test_record.py) build two synthetic Bitcoin blocks, serialize and read OpenTimestamps proofs and simulate Ethereum replies. They write disposable examples under `vectors/` when given `--vectors`. The [Solidity tests](test/Alexandria.t.sol) replay the three binary calls in a local EVM and follow another edition. Card IDs 800 and 910 are placeholders. The local registry address differs from the example address. This exercise tests the encoding and state transitions. It does not exercise a live node, a mint, an actual publisher or chain consensus.

On 29 December 2026 the [example](example.json) covered three TSV files totaling 1,174,632 bytes. The 1,050-byte manifest had SHA-256 `afe98cecbcd7c389b42b472259057152bbe2d582280e1e6de23f72e34b22ecc2`. The three calls occupied 1,508, 836 and 1,508 bytes respectively. In the local Foundry gas report the largest calls to publish, seal and link used roughly 1.03 million, 573 thousand and 1.06 million gas. At an assumed 1 gwei per gas, 2.66 million gas costs 0.00266 ETH before deployment, wallet overhead and minting. Repeat the estimate with the final calldata, wallet and network conditions.

## What the two chains record

1. Freeze a release. The manifest includes the funding card, the root cited by that card, credit, scope, counts, omissions, storage instructions and two commitments to the inventory. Its SHA-256 is the release ID, called `root` here. The first Bitcoin proof starts at this digest.
2. Call `publish(card, previous, manifest, anchor)` on the [registry](src/Alexandria.sol). It stores the exact manifest bytes under their SHA-256 and the first Bitcoin reference. The contract records the funding card separately. Card #593 starts with 32 zero bytes for `previous`. For later cards use the exact root that card cites.
3. Wait for Ethereum finality. The return statement binds this root to the chain, registry, transaction, canonical block, log index and digest of the complete publish call. Timestamp the exact statement bytes on Bitcoin. This second proof covers the first publication, including its Bitcoin reference. It cannot cover later actions.
4. Call `seal(root, evidence)` once with the statement and the second Bitcoin reference. This makes the return evidence readable on Ethereum. After finality, include the generated `alexandria` object in the next card’s metadata. Its two Ethereum references identify both writes. Its two Bitcoin references identify the corresponding transactions, blocks and detached proofs.
5. After mint, confirm the collection and token ID independently. Check the actual metadata and call `link(nextCard, root, referenceData)`. The registry keeps the exact pointer. Token IDs must increase but need not be consecutive. Multiple releases can belong to one card. Before mint choose one closing manifest for the work, with an index of all relevant releases in its package.

There is no circular digest. A pending receipt or a reorganization delays the next step. Keep the public package available while waiting. A missing successor card never prevents the first four steps.

## Prepare unsigned calls

The [reader](record.py) never signs, broadcasts or requests a private key. Use a fresh working directory outside Git. Put the frozen public package in `payload/` and the reviewed [release description](example.json) in `release.json`. Replace every example value. Choose a stable, independently retrievable package locator before hashing. Keep the manifest, inventory and subsequent proofs outside that package. The counts describe covered material and require a curator’s review. The tool counts package members separately.

```sh
uv run --locked python publication/record.py WORK
uv run --locked python publication/record.py WORK --rpc ETHEREUM_RPC
uv run --locked python publication/record.py WORK --rpc ETHEREUM_RPC --next-card TOKEN_ID
```

Use a trusted endpoint without secrets in its URL. Rerun after each new piece of evidence. The reader stops at the first missing file and refuses to overwrite changed outputs. Send any approved binary call as calldata to the reviewed registry with zero value through the publisher’s normal wallet process. Ask a separate reviewer to decode every call and compare it to the package.

| Output | Supply before continuing |
| --- | --- |
| `inventory.json` and `manifest.json` | Stamp the exact manifest with the [OpenTimestamps client](https://github.com/opentimestamps/opentimestamps-client) and upgrade the proof. Supply `manifest.json.ots`, `manifest.bitcoin.json` and `manifest.block`. |
| `publish.bin` | Save the Ethereum transaction hash in `publish.tx`. Wait for finality. |
| `return.json` | Stamp these exact bytes. Supply `return.json.ots`, `return.bitcoin.json` and `return.block` for a later Bitcoin block. |
| `seal.bin` | Supply `seal.tx` after the second registry write. |
| `card.json` | Stop until the next Alexandria mint. Retrieve that token’s JSON from its actual URI, save as `minted.json` and supply its ID with `--next-card`. |
| `link.bin` | Save the final transaction hash in `link.tx`. Check the resulting `linked.json` and archive the evidence. |

For each Bitcoin checkpoint, obtain `{"height":123,"hash":"…"}` independently from a trusted synchronized Bitcoin node after the agreed confirmation depth. Replace the example with the integer height and lowercase block hash at that height. Save the corresponding raw binary block in the matching `.block` file. The reader checks the transaction tree, header hash, proof subject and a transaction ID on the proof path. A pending proof or an unsupported path stops the run. Freeze each completed proof before using its SHA-256. Preserve any subsequent upgrades separately.

On Ethereum the reader queries [JSON-RPC](https://ethereum.org/en/developers/apis/json-rpc/) for chain ID 1, the successful receipt, the finalized height and the canonical block containing the transaction. It requires one matching `Recorded(bytes32 indexed callDigest)` log from the configured registry. The digest is SHA-256 of the exact calldata at the registry. A publishing Safe can make the internal call. Repeat with independent nodes. The program trusts the Bitcoin checkpoints and Ethereum node. It does not verify consensus, authenticate the registry owner or fetch the NFT metadata itself.

## Reproduce the bytes

Encode JSON as UTF-8 with keys sorted by Unicode code point, no whitespace between tokens, no BOM or final newline, no Unicode normalization and the string escaping used by Python’s `json.dumps(ensure_ascii=False)`. Use unique keys, integers and lowercase hex. Ethereum addresses and transaction and block hashes carry `0x`. SHA-256 values and Bitcoin hashes omit it.

The inventory is an array of `[relative path, byte length, lowercase SHA-256]` rows sorted by slash-separated ASCII path. Package files must stay fixed during the run. A leaf is SHA-256 of byte 0 followed by the encoded row. Hash adjacent pairs as byte 1 followed by both raw digests. Carry an odd final digest unchanged. Repeat until one remains. An empty package fails. The manifest binds both the tree and the exact inventory bytes. A reader can check the inventory without holding any media.

## Recover from a card

Read `alexandria.published.registry` and `alexandria.root`. Independently check the collection, chain, contract bytecode, publisher and their authority. Compare the encoded fragment to `pointer(tokenId)` and the root to `cites(tokenId)`. Read `manifest(root)`, `fundedBy(root)`, `first(root)` and `completion(root)`. Compare all repeated fields. Follow `previous` back to the release cited by the funding card. Stop at #593. Retrieve the package by its locator and both proofs by digest from independent custodians. Repeat the steps above from those files. A lost proof, missing copy or mismatched field must remain visible in the report.

The contract enforces order, size limits and publisher authority. It cannot validate the facts inside JSON, the existence of a mint, a Bitcoin proof or a funding claim. A publisher can make a false or irreversible entry. Preserve corrections under fresh roots naming the affected root and reason in `correction`. Search `Published` events for later records of the same funding card. A correction cannot rewrite a card’s original citation.

The publisher address cannot change after deployment. Use a Safe that needs approval from more than one signer, for example two of three. Its signers can change while its address stays the same.

Before production, agree on publisher control and replacement, review the contract independently, verify the mint pipeline preserves the fragment, simulate failed and delayed writes and repeat the [recovery exercise](../docs/plan/publication.md) without project infrastructure. If a publisher is lost or the sequence breaks, preserve the old registry and require an explicit documented migration.
