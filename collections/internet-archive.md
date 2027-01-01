# How Alexandria records Internet Archive files

Each row of a list holds a file’s SHA-256 and the SHA-1 that the Internet Archive publishes for it. The list has no dates. The names, sizes and dates belong in the [finding aid](../docs/publication.md#pair-each-list-with-a-finding-aid), which is not published yet.

## Which files

For videos, Tito’s census reads the uploaded files and the video copies the Archive makes from them, so a reader with either version has something to match. It leaves out files the Archive marks private. The first plan covered only the uploads. The copies were added because it is easier to narrow a list later than to read the files again.

## Which date

The Archive keeps two dates for an item. Its [metadata documentation](https://archive.org/developers/metadata-schema/index.html) defines both.

| Field | Name on archive.org | Meaning |
| --- | --- | --- |
| `publicdate` | Date archived | The time the item was created on archive.org |
| `addeddate` | Date added | Before December 2019, the time the item was created. Since then, the time it joined public search |

The finding aid will give both. The census uses `publicdate` to decide which files to read first, because it has one meaning for every year. The Archive’s software sets it, and uploaders cannot edit it. The Archive has not confirmed this choice. A different choice would change the reading order, and no file would need a second read.

## Where a date looks wrong

Either date can be wrong. We compared the dates of 2,545 early video items with the times of their files. For 28 items the files are years newer than `publicdate`. Fourteen of them are television recordings that carry the broadcast date.

The census keeps such items. The finding aid will give the Archive’s dates unchanged and mark the ones that look wrong. The dates do not affect the proof that a file existed, which comes from the SHA-256 and the list’s own timestamp.
