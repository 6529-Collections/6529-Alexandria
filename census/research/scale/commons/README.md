# Wikimedia and DBpedia observations

On 29 December 2026, eight selected [Wikimedia Commons categories](measured.csv) returned 59,268 distinct file pages, 634,196,789,802 bytes and 59,268 distinct publisher SHA-1 values. Each current file had both a size and a digest. The four national Wiki Loves Monuments categories account for 52,313 of these files and 613,004,894,086 bytes. Lead 154 combines leads 150 through 153 and contributes no additional bytes.

[The observations](commons.csv) describe specific categories, snapshots, releases or samples. Category membership alone cannot establish custody or institutional participation. The totals exclude nested categories, thumbnails and version history. MediaInfo is a separate metadata dump. The 2019 Internet Archive sample includes derivatives and provides no measure of overlap with the Commons categories. The 2009 AWS figure is a historical estimate. The DBpedia publisher lists the English object file's SHA-256 and size, but the linked download returned HTTP 404. The recent changes sample describes the Action API only. Leave EventStreams volume and hash availability open.

## Repeating the category measurement

Run [measure.py](measure.py) with Python 3 and requests in a clean working directory. The script follows [categorymembers](https://www.mediawiki.org/wiki/API:Categorymembers) continuation tokens and requests [imageinfo](https://www.mediawiki.org/wiki/API:Imageinfo) size and SHA-1 for direct files. It deduplicates by page ID and reports missing size or digest fields as omissions. Responses and per-category tables stay in the local cache. Run in another empty directory for a fresh observation. Categories and files can change during pagination.

Each table contains numeric page ID, size in bytes and lowercase SHA-1 separated by tabs, sorted by numeric page ID, with one LF per row. The SHA-256 in measured.csv covers that UTF-8 table. This pass read metadata only. Independent verification of file contents requires reading the media. Decimal TB uses 1,000,000,000,000 bytes.

## Which Commons files appear in the 2017 journal?

None of the 59,268 publisher SHA-1 values appeared in the first 554,319,993 entries of the [Internet Archive journal](https://archive.org/download/opentimestamp-internetarchive-dataset/initial-ia-timestamp-calendar/journal) committed in [Bitcoin block 465751](https://blockstream.info/block/000000000000000001cf05ac56d8fa6d72b0c97ad2b78e109655011b9c6700fa) on 10 May 2017. The [results by lead](overlap.csv) include each direct category, the four-country union and the union of all eight categories. The [input](files.csv) preserves page IDs, sizes and digests. Lead 154 has no separate input rows.

The 2025 competition alone supplies 52,313 of the files. The comparison asks whether the digest of each observed version already appeared in that specific commitment. It cannot answer whether the Internet Archive holds that file today or held an earlier version, a different encoding or a thumbnail.

To repeat the [comparison](compare.py), run the following from the Alexandria repository root, replacing DIRECTORY with the directory containing these observations and JOURNAL with the local journal file.

```sh
python DIRECTORY/compare.py JOURNAL census/research/verification/scales/history/scan.py
```

The script reconstructs and checks the eight table digests before calling the [existing reader](https://github.com/6529-Collections/alexandria/blob/main/census/research/verification/scales/history/scan.py). The reader includes the last 241,421 entries only in its SHA-256 check of the complete journal. It recovered the expected Detroit thumbnail digest at zero-based index 56,630,749 as a positive control. Counts exclude that control. See the [historical reconstruction](https://github.com/6529-Collections/alexandria/tree/main/historical/2017) for separate verification of the Bitcoin commitment.
