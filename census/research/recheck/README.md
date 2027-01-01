# Rechecking unresolved collections

The Louvre and Joconde illustrate why a custodian matters. Lead 115 named the Louvre. The [French government catalogue](https://www.data.gouv.fr/datasets/collections-des-musees-de-france-base-joconde) identifies the Ministry of Culture as the publisher of Joconde, a national catalogue. On 29 December 2026 its [resource metadata](https://www.data.gouv.fr/api/1/datasets/5b448216a3a729752eb11d6f/) reported 1,263,913,477 bytes for the CSV. The file describes museum objects. Its size tells us nothing about the volume of the underlying images.

## What changed

We revisited all 378 pending [attributions](../access/attribution.tsv) and 411 leads left open in the [inventory search](../inventories/search.tsv). The [recheck](attribution.tsv) preserves the IDs and the two groups. All findings date to 29 December 2026.

| Earlier group | Leads | Exact | Subset | Proposed correction | Pending |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pending attribution | 378 | 0 | 15 | 3 | 360 |
| Open search | 411 | 1 | 22 | 10 | 378 |
| Total | 789 | 1 | 37 | 13 | 738 |

All 51 findings remain provisional. An exact match concerns the named service and custodian, such as the [POLIN Museum's Wirtualny Sztetl](https://www.sztetl.org.pl/) at ID 2004. A subset can be a single item, a catalogue or a description of a digitisation project within the named collection. A proposed correction asks the reader to check the title or responsibility for the material. For example, the host and the contributing archive can differ. Pending means the evidence fell short. The 738 pending leads still need identification or attribution work. No row establishes completeness or permission to read the files.

## Search and review

DeepSeek proposed two searches per lead, one for local terminology and another for a release or alternative source. The query columns record search terms. Names and domains in those terms are hypotheses. We compared the new excerpts with earlier results and required an identifying phrase in the cited source title or excerpt. Two further passes reviewed attribution and scope for candidate matches. These reviews used the same model and can repeat an error. We set aside weak matches and retained a source link for each provisional finding.

Use the source and scope fields together. Reopen the linked catalogue and check the collection identifier, location, contributor and rights. A query can return different material when repeated. The next check column suggests where to continue. The original survey rows remain unchanged.

## Eight metadata checks

The [separate observations](examples.csv) describe the Joconde export, twelve table links in the [Jordan Department of Statistics education directory](https://jorinfo.dos.gov.jo/Databank/pxweb/en/PopulationStatistics/PopulationStatistics__Education) and one file in each of six Internet Archive items. The Archive lists MD5 and SHA-1 values for the six files. Three TAR packages carry a restriction flag. A missing flag on a PDF supplies no rights information. We read metadata only and did not recompute the reported digests.

Lead 401 remains pending. A [mathematics textbook](https://archive.org/details/bigideasmathcour0000lars) demonstrates the availability of file metadata. That evidence alone does not establish membership in the proposed collection. The eight checks stand apart from aggregate size and checksum coverage.

## Reproduce the checks

Run the [offline report](report.py) with Python 3.12 from the repository root. It checks IDs, statuses, links for valid syntax and selected metadata fields. The optional second command joins the results to the full [access export](../access/README.md) using an unused output name. The new columns begin with `recheck_` or `example_`.

```sh
python census/research/recheck/report.py
python census/research/recheck/report.py alexandria.csv recheck.csv
```

To refresh the eight observations with Requests installed, run [the reader](examples.py) in a fresh directory. Keep the output separate from the dated survey. Live changes can produce different rows or stop the reader.

```sh
python -X utf8 examples.py > new-examples.csv
```

## Measurements beyond the searches

The three readers recorded 74 size observations on 29 December 2026. Of those, 57 have checksum evidence. These observations overlap 34 of the 789 leads under review. A measurement of a particular package cannot resolve the attribution of an entire collection. The export marks IDs 711 and 2285 as related material only.

The [Chronicling America directory](https://chroniclingamerica.loc.gov/data/batches/) contained 3,128 names ending in `_ver` and two digits. Starting with the first sorted directory, we took every 39th. The [81 declarations](archives/bags.csv) cover 2,118,291 payload files totaling 5,529,036,940,008 bytes. Scaling the sample mean to all 3,128 directories gives **213.516 TB**. The directory order can bias the estimate and several versions can include the same pages. We reproduced the MD5 of the first manifest against the tag list. Its 30,767 entries describe payloads we did not read.

The [archive survey](archives/results.csv) also covers 34 Internet Archive leads. The [1,003 file records](archives/files.csv) carry MD5 and SHA-1 values for selected original PDFs, ZIPs and TARs totaling 166,945,658,861 bytes. Eighteen entries have a restriction flag. A title match does not establish geographic coverage.

The [university survey](universities/results.csv) gives first-page samples from 18 repositories. The [303 bitstreams](universities/files.csv) total 1,970,994,528 bytes with 302 distinct MD5 values. Three entries describe ORE metadata. The [17 transfer estimates](universities/scenarios.csv) multiply the first decoded JSON response size by the reported result count and divide by the number of rows sampled. Each includes the response envelope. These estimates exclude document files and depend on how closely later pages resemble the first.

The [government survey](government/results.csv) covers 17 PDF samples and 38 ZIP packages. The [2,839 CRC32 values](government/files.csv) describe individual members inside the archives. A CRC can help check a transfer. It cannot serve as a cryptographic fingerprint of the ZIP.

Run [measure.py](measure.py) after the recheck export to reconcile the file tables and append the sample columns. A decimal TB equals one trillion bytes. Use a new output filename. The readers in each directory use Python 3.12 and Requests. Run them in fresh directories to preserve the dated observations.

```sh
python census/research/recheck/measure.py recheck.csv survey.csv
```
