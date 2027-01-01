# Alexandria Technical Specification · Draft v1

Tito Jankowski’s [Alexandria](CREDITS.md) records a set of file fingerprints and the date by which the list existed. This draft describes the records a second reader can reproduce today. The [first edition](editions/001.md) calls for additional networks. Tito has yet to approve a version 1 release.

## File and list

**F1.** The fingerprint is SHA-256 of the complete file bytes, in order, without decoding, conversion or a filename. A reader compares all 32 bytes. A missing fingerprint establishes absence from this list alone.

**F2.** In the three Prelinger lists each row contains the lowercase 64-digit hexadecimal SHA-256, one tab, the lowercase 40-digit hexadecimal SHA-1 identifier supplied by the archive and one LF byte. The identifier links the row to the archive’s catalogue. A reader uses SHA-256 for the match.

**F3.** The builder emits ASCII with no byte order mark. The first three lines below each end with LF. Replace `LABEL` with the collection name and `<TAB>` with byte 09. The label contains printable ASCII, with no leading or trailing space.

```text
# Archive: Internet Archive
# Collection: LABEL
sha256<TAB>sha1
```

**F4.** The builder takes one row per distinct SHA-256 and orders rows by ascending SHA-256 bytes. Repeated reads with the same size and identifiers collapse into one row. Conflicting sizes or identifiers stop the build. The annual inventory retains the separate source file count. The list alone cannot recover it.

**F5.** The list digest is SHA-256 of every byte including the comments and final LF. The list root commits to the set of fingerprints. Two lists with different labels can have the same root and different digests.

**F6.** Future lists have a small and a full version. The small list follows F2. Where the archive publishes no SHA-1, it carries the archive’s MD5. Where there is neither, it carries the file’s path. The full list adds the item and file name, size, dates and other fields the archive publishes. Each version has its own digest and Bitcoin timestamp. The identifier helps a reader find a file and track completed work. It adds no security.

## List root

**R1.** Decode the first column into 32-byte values, remove duplicates and sort in ascending byte order. Reject an empty set. For each value compute SHA-256 of byte 00 followed by that value. For each adjacent pair compute SHA-256 of byte 01 followed by the left then right 32-byte results. Carry an unpaired last result unchanged. Repeat until one result remains. This is the tree shape used in [RFC 6962, section 2.1](https://www.rfc-editor.org/rfc/rfc6962#section-2.1).

**R2.** Tito’s earlier [Gutenberg list](collections/README.md) uses ten tab-separated columns. Skip the lines beginning with `#`. Take the first column as in R1. Use the decoded values directly as leaves and SHA-256 of each concatenated pair with no prefix. The index selects this method only for Gutenberg.

## Receipt

**Receipt 1.** The receipt is a separate ASCII file. Each field occupies one line, beginning with `# `, followed by its name, a colon, a space and its value. Reject duplicate fields. The [index](evidence/index.json) records each receipt’s digest separately. Keep the bytes of every receipt, including earlier variants.

| Field | Reader action |
| --- | --- |
| `List-File-SHA-256` | Compare the full lowercase digest from F5. |
| `List-Root` | Compare the root from R1 or R2 for a text list. |
| `Signature` | Decode standard Base64 to recover the signed Arweave item header. Apply Receipt 2. |
| `Arweave-Post`, `Arweave-Bundle` | Read the item and bundle identifiers. The combined field `Arweave-Proof` holds both in that order, separated by a space. Reject a receipt that supplies both forms. |
| `Bitcoin-Proof` | Decode standard Base64 as a detached OpenTimestamps proof. Apply Receipt 3. |
| `Ethereum-Proof` | The December records say `none`. This reader makes no Ethereum claim. |

**Receipt 2.** For a supplied text list, verify the [ANS-104](https://github.com/ArweaveTeam/arweave-standards/blob/master/ans/ANS-104.md) type 1 signature over the item with the exact list as data. The item ID is SHA-256 of the signature, encoded as unpadded Base64url. Compute the wallet address the same way from the owner bytes. Compare it to the address [Tito identifies](https://lost-landscapes-test.netlify.app/) for this set, `IDv8aBjXwTcj9g1NQR2-l74GJNAw84_9VGtJGDGrpQ0`. This verifies control of that key for the signed bytes. Bundle inclusion and the signer’s civil identity require separate evidence.

**Receipt 3.** Require a SHA-256 proof starting at the list digest. Follow the OpenTimestamps operations to each Bitcoin block header attestation. Require at least one. At each attested height, compare the result to the header’s transaction Merkle root and compare the computed block hash to the recorded hash. Report the earliest height and its header time in UTC. A reader accepts the recorded headers as inputs or checks them against an independent Bitcoin view. A block time gives a historical reference with limited precision.

**Receipt 4.** A receipt without the list permits a check of the proof against a stated digest. The reader reports that narrower result. It cannot check a file match, the signature over the missing bytes, the list root or the archive’s coverage.

## Test vectors

Run [the demonstration](tools/census/README.md) to reproduce the first vector. The files contain the ASCII bytes `abc`, an empty byte string and another copy of `abc`.

| Value | Lowercase hexadecimal |
| --- | --- |
| SHA-256 of `abc` | `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad` |
| SHA-256 of the empty file | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Two distinct files, R1 | `fb12d6ae208106a73219c7c61bcebf429a6d9ae5c1dc35159a205814458234c5` |
| Lost Landscapes, 117,094 bytes, F5 | `b7a7a731321c9b3406e26d24f470353d89371593bea23d9f360dbf276c64c575` |
| Lost Landscapes, 1,104 values, R1 | `bc3683eb98222e92aaea2ea3bf7b91b0a34f62d096478432bd2f6898cfcc8095` |

## Decisions before release

The Bitcoin path above has published examples. Ethereum and 6529 Chain each need a named network, a precise statement of which digest the transaction records, an inclusion proof, a finality rule and a public example that two readers can reproduce. Keep each new attestation beside the old receipt. A later publication establishes its own date. It cannot move an earlier record back in time.
