# How Alexandria records Internet Archive files

Each row of a list holds a file’s SHA-256 and its SHA-1. The Internet Archive publishes the SHA-1 for most files, and [rule F2](../SPECIFICATION.md#file-and-list) names the 12 rows where it comes from Tito’s read. The list has no dates. The names, sizes and dates belong in the [finding aid](../docs/publication.md#pair-each-list-with-a-finding-aid), which is not published yet.

## Which files

For videos, Tito’s census reads the uploaded files and the video copies the Archive makes from them, so a reader with either version has something to match. It leaves out files the Archive marks private. The first plan covered only the uploads. The copies were added because it is easier to narrow a list later than to read the files again.

## Which date

The Archive keeps two dates for an item. Its [metadata documentation](https://archive.org/developers/metadata-schema/index.html) defines both.

| Field | Name on archive.org | Meaning |
| --- | --- | --- |
| `publicdate` | Date archived | The time the item was created on archive.org. The Archive sets it when the item’s first catalog task finishes, which can be later if the media came later |
| `addeddate` | Date added | Before December 2019, the time the item was created. Since then, the time it joined public search |

The finding aid will give both. The census uses `publicdate` to decide which files to read first, because its definition did not change in December 2019. The Archive’s software sets it, and uploaders cannot edit it. The Archive has not confirmed this choice. A different choice would change the reading order, and no file would need a second read.

## Where a date needs a closer look

On 31 December 2026 we checked the 2,545 video items with a `publicdate` through 2003, as listed by the Archive’s [advanced search](https://archive.org/advancedsearch.php) on 30 December. We compared `publicdate` with `addeddate` and with the modification times of the uploaded videos in the Archive’s metadata. Of these items, 20 had no such file time.

| Result | Items |
| --- | ---: |
| The video is at least two years newer than `publicdate` | 79 |
| Of those, `addeddate` is also years later | 14 |
| Of those, the item is a television recording and both dates give the broadcast time | 14 |
| Of those, the two dates agree and only the file is newer | 51 |

A file’s time can change when someone replaces the file, so a newer file alone does not show that a date is wrong. The first two groups of 14 have a second sign.

The census keeps all 79 items. The finding aid will give the Archive’s dates unchanged and mark the 28 items with a second sign. The dates do not affect the proof that a file existed, which comes from the SHA-256 and the list’s own timestamp.
