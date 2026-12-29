# Four collections to test first

On 29 December 2026 we compared four ways to reach a digital record. The institutions report the collection counts below. We measured one Louvre response. We have no verified collection totals in bytes or decimal TB for any of the four. Internet Archive coverage remains unknown in each case.

| Custodian and collection | Reported scale | First unit to check | Access |
| --- | --- | --- | --- |
| Library of Congress, Chronicling America | [Over 23 million newspaper pages in August 2026](https://blogs.loc.gov/thesignal/2026/08/yarasavage-new-ocr-reprocessing/) | One version of the text for a single page | [Bulk OCR batches and JSON index](https://www.loc.gov/collections/chronicling-america/datasets/) |
| Musée du Louvre, Collections | [Over 500,000 works represented](https://collections.louvre.fr/en/page/apropos) | One catalogue entry at a recorded time | [JSON by object identifier](https://collections.louvre.fr/en/page/documentationJSON) |
| Bundesarchiv, Digitales Bildarchiv | [About 430,000 images searchable and available to order](https://www.bundesarchiv.de/im-archiv-recherchieren/archivgut-recherchieren/nach-medienart/bilder-und-plakate/) | One identified image version | [Search and ordering](https://www.bild.bundesarchiv.de/) |
| Jordan, Ministry of Education and National Center for Curriculum Development | Total unknown | One textbook edition in Arabic | [Ministry publication](https://moe.gov.jo/sites/default/files/newsfiles/lmy.pdf) and [curriculum centre catalogue](https://www.nccd.gov.jo/ar/pages/TextBooksGrade/68) |

## A newspaper page can acquire new text

The Library reported reprocessing more than 425,000 pages with improved optical character recognition. An old capture can preserve the same scan with a different transcription. Start with a reprocessed batch and retain its creation date. Record compressed transfer bytes separately from the total size of the extracted texts. Map each page to its newspaper identifier, date, edition and sequence. Compare the exact text bytes to Internet Archive copies for that page. Our automated request for the dataset index returned HTTP 403. We did not download a batch.

## A museum record can change without a new photograph

We read the [JSON for Louvre record cl010277627](https://collections.louvre.fr/ark:/53355/cl010277627.json). The decoded HTTP body contained 26,479 bytes. Its SHA-256 was `d29b90285a85405747e35b764f35550aef49d0df06c1636c40c91d1f6d9b1dd2`. This measures one catalogue response. It excludes the linked image files. A future response can differ.

Check Wayback captures of the JSON URL separately from the human-readable page and each image URL. Retrieve the original response body where permitted. A change in attribution or provenance can make an earlier catalogue version worth preserving even when the photograph stays the same.

## A photograph can circulate at several resolutions

The Bundesarchiv reports about 20 million pictures, aerial photographs and posters in its holdings. Its online selection covers only part of that material. Ask for a dated export of catalogue identifiers, file lengths, resolutions and any available checksums. Use the archival reference to find candidates at Wikimedia Commons and the Internet Archive. Compare each rendition separately. Record a lower-resolution copy as a derivative. An order page gives no evidence that a reader can obtain the master in bulk.

## A schoolbook needs an edition

The Ministry hosts a [grade 11 volume on democracy and participation in public life](https://moe.gov.jo/sites/default/files/newsfiles/lmy.pdf). Its publication page identifies the first semester, the curriculum centre and the school year 2022–23. The centre also lists grade one materials by subject, semester and role. Keep a pupil’s book, exercises and teacher’s guide separate. Our direct request for the Ministry PDF timed out. Its length and digest remain unknown.

Index the Arabic title, grade, semester, edition, school year and ISBN where present. Compare archived copies from both publishers by edition and then by file digest. A reused URL can hide a revised textbook. Confirm the permitted use before retaining or distributing a copy.

## What to report

For each pilot, publish the selection rule, sample size, retrieval date and counts of exact matches, derivatives, catalogue references alone, unsuccessful searches and inaccessible files. Keep unresolved cases in the denominator. A failed request cannot establish that the Internet Archive lacks the file.
