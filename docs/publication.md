# Publishing the next annual record

Tito Jankowski’s [first edition](../editions/001.md) starts with the earliest publicly downloadable video files at the Internet Archive. This procedure proposes how to document a year so that another custodian can repeat the work.

1. **Freeze the selection.** Record the archive, query, retrieval time, result order, eligibility conditions and inventory digest. Ask the archive which field identifies the first public upload. Keep works with an unknown upload year separate. Film production dates and file modification dates answer different questions.
2. **Arrange the read.** Ask the archive to run [Tito’s census](../tools/census/README.md) beside its storage. If it prefers an external read, agree on the allowed files, rate and retry policy. Keep restricted files out of the run.
3. **Account for every file.** Reconcile the snapshot against successful reads, repeated content, exclusions, refusals and unresolved errors. Publish the categories and counts. Explain each gap without disclosing restricted names. Describe an unfinished year as partial.
4. **Rebuild the list.** Record the tool revisions, settings and input digests. Ask a second operator to compare the output bytes, root and row count. Distinguish a repeat of the file reads from a rebuild using the same census output.
5. **Publish the evidence.** Preserve the exact list on Arweave. Keep the signed item header and the completed timestamp proof. Publish the list and receipt locations, file sizes, digests, signing wallet and coverage note. Record who checked each claim and when. An independent reader retrieves the public copies and repeats the checks.
6. **Record the cost.** Link spending to the relevant year and [edition](../editions/001.md). Record the amount left for the next year. Ask another custodian to retain a complete copy.

## Pair each list with a finding aid

Each row of a list holds a file’s SHA-256 and the custodian’s identifier for it. A [finding aid](https://dictionary.archivists.org/entry/finding-aid.html) is a second file that gives the name and location of every file on the list, with the other fields in [rule F8](../SPECIFICATION.md#file-and-list). Tito has not published a finding aid or set its file format.

Preserve the list in independent storage, such as Arweave. Ask several independent custodians to keep copies of the finding aid. A reader checks a copy by comparing its digest with the one in the timestamp. Publish a name or path only if the custodian already shows it to the public.

If every copy of the finding aid is lost, a reader can look up the list’s identifiers in the custodian’s catalogue, as long as the catalogue is available and still lists them. A test on 1 January 2027 used the SHA-1 values in Tito’s three Prelinger lists and an unpublished copy of the Internet Archive’s catalogue, saved on 17 December 2026. The lookup returned file names for 11,067 of 11,079 rows. The other 12 are `_files.xml` indexes, for which the archive publishes no SHA-1. Lookup by MD5 or path is untested.

## Corrections

Keep the original record accessible. Publish the replacement under a new identifier with its own date and a link to the earlier digest. State which rows changed and why. Additions to an existing proof get their own receipt. Cite the earlier date only for bytes that the earlier proof covers.

## Link the record to the next Alexandria card

The [proposed publication strategy](plan/publication.md) adds a Bitcoin timestamp of the finalized Ethereum publication to the first Bitcoin proof of the manifest. Preserve the exact list and its own receipt as described above. Use the [rehearsal](../publication/README.md) to check the additional evidence. Release the results when ready. The next Alexandria Meme Card would carry a reference to that account and identify its own scope separately.

## Review and stewardship

Tito leads the artistic and archival work. Tito and the 6529 maintainers review repository contributions through pull requests. A merge records a software or documentation change. An archive’s endorsement, a Museum acquisition and a payment each need their own evidence.

We expect the Museum’s work on Alexandria to continue across editions. As Tito adds collections, the Museum can help readers trace each edition from the artwork and its funding to the files it covers. The longer task is to keep earlier lists and receipts available and to repeat the checks as archives move or software changes. Each new edition needs its own scope and funding decision.

The proposed public home is the [6529 Network Museum](https://6529.io/museum/network), under `/museum/network/alexandria`. The record and software work independently of that future page.
