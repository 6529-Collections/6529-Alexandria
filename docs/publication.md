# Publishing the next annual record

Tito Jankowski’s [first edition](../editions/001.md) starts with the earliest publicly downloadable video files at the Internet Archive. This procedure proposes how to document a year so that another custodian can repeat the work.

1. **Freeze the selection.** Record the archive, query, retrieval time, result order, eligibility conditions and inventory digest. Ask the archive which field identifies the first public upload. Keep works with an unknown upload year separate. Film production dates and file modification dates answer different questions.
2. **Arrange the read.** Ask the archive to run [Tito’s census](../tools/census/README.md) beside its storage. If it prefers an external read, agree on the allowed files, rate and retry policy. Keep restricted files out of the run.
3. **Account for every file.** Reconcile the snapshot against successful reads, repeated content, exclusions, refusals and unresolved errors. Publish the categories and counts. Explain each gap without disclosing restricted names. Describe an unfinished year as partial.
4. **Rebuild the list.** Record the tool revisions, settings and input digests. Ask a second operator to compare the output bytes, root and row count. Distinguish a repeat of the file reads from a rebuild using the same census output.
5. **Publish the evidence.** Preserve the exact list on Arweave. Keep the signed item header and the completed timestamp proof. Publish the list and receipt locations, file sizes, digests, signing wallet and coverage note. Record who checked each claim and when. An independent reader retrieves the public copies and repeats the checks.
6. **Record the cost.** Link spending to the relevant year and [edition](../editions/001.md). Record the amount left for the next year. Ask another custodian to retain a complete copy.

## Keep a small list and a full list

Preserve the small list on Arweave, where each byte has a one-time price. Keep the full list with several independent custodians. Its timestamp lets a reader check any copy. Include item and file names only when the archive already shows them to the public.

If every full list is lost, the small list leads back to the archive’s catalogue without reading the files again. A test on 1 January 2027 matched the SHA-1 values in Tito’s three Prelinger lists to a catalogue copy saved on 17 December 2026. It returned file names for 11,067 of 11,079 rows. The other 12 are the Internet Archive’s own `_files.xml` indexes, which have no published SHA-1. Recovery depends on the archive still holding the file and its checksum. Identical files return every location.

## Corrections

Keep the original record accessible. Publish the replacement under a new identifier with its own date and a link to the earlier digest. State which rows changed and why. Additions to an existing proof get their own receipt. Cite the earlier date only for bytes that the earlier proof covers.

## Link the record to the next Alexandria card

The [proposed publication strategy](plan/publication.md) adds a Bitcoin timestamp of the finalized Ethereum publication to the first Bitcoin proof of the manifest. Preserve the exact list and its own receipt as described above. Use the [rehearsal](../publication/README.md) to check the additional evidence. Release the results when ready. The next Alexandria Meme Card would carry a reference to that account and identify its own scope separately.

## Review and stewardship

Tito leads the artistic and archival work. Tito and the 6529 maintainers review repository contributions through pull requests. A merge records a software or documentation change. An archive’s endorsement, a Museum acquisition and a payment each need their own evidence.

We expect the Museum’s work on Alexandria to continue across editions. As Tito adds collections, the Museum can help readers trace each edition from the artwork and its funding to the files it covers. The longer task is to keep earlier lists and receipts available and to repeat the checks as archives move or software changes. Each new edition needs its own scope and funding decision.

The proposed public home is the [6529 Network Museum](https://6529.io/museum/network), under `/museum/network/alexandria`. The record and software work independently of that future page.
