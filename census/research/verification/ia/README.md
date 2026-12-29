# Internet Archive collection catalogue screen

On 29 December 2026 we compared 2,838 leads against 100,353 distinct Internet Archive collection identifiers. The screen yielded 22 specific name or identifier candidates, 330 additional leads with custodian names only and 2,486 without a qualifying candidate. All leads reached the local comparison step. A successful lookup can identify a place to look for related records. It cannot measure byte coverage. Leave file overlap unknown for every result from this screen.

## Repeat the lookup

With Python 3.11 or later and requests installed, run the scripts from a fresh directory. Run the scripts in a fresh copy of this directory. The [inputs](inputs.csv) retain the two names and Archive details URLs used by the matcher. The original research queue had SHA-256 `fdfa00edeb9bd97ad8fabd0dde8c6866a8182ebc927e36eff12d5a522b5ca30f`. The numeric lead ID counts data rows from one in original order.

```sh
python scrape.py
python match.py inputs.csv
python counts.py
```

The [search service](https://archive.org/developers/search.html) returned 11 pages from `https://archive.org/services/search/v1/scrape`. The query was `mediatype:collection AND NOT identifier:fav-*` with 10,000 results per request. We followed the returned cursor until exhaustion and checked for repeated identifiers. The exclusions remove personal favorites by identifier prefix. The results include collection entries such as Archive-It partners, newspapers and podcast series. They exclude ordinary item records as search targets. We did not query Wayback CDX, crawl individual websites or compare media files.

Keep the local `snap/` files and `observed-pages.json` checksums for repeat comparisons. The index changes over time. The script checks remaining results against this snapshot within a tolerance of 500 and stops if the index changes further. The matcher requires 100,353 unique IDs. Compare the new page digests with [the originals](pages.json) and the observed counts with the [saved counts](candidate-counts.csv). For a different snapshot review the size, update the expected total in both scripts and adjust the page limit. Never interpret a retrieval failure as zero hits. Retrieving the same query later can yield a different set.

## Read the results

In `ia.csv`, query contains the two original names as a JSON array. The matcher folds case, strips combining marks after NFKD normalization and splits punctuation into spaces. It checks whole phrases in titles, identifiers, creators and contributors, filtering short labels, generic names and selected ambiguities. The exact filters are in `match.py`. The hits field counts qualifying collection records across all classes, the example points to the highest class found and ids lists up to 20 identifiers. Equal classes favor a title equal to the custodian name, then shorter titles and identifier order.

| Status | Leads | Evidence to inspect |
| --- | ---: | --- |
| id_candidate | 3 | The supplied Archive details URL identifies a catalogue record. The supplied label can still be wrong. |
| name_candidate | 6 | The collection and a title agree after normalization. |
| both_candidate | 1 | A collection phrase and custodian term occur in the record. |
| phrase_candidate | 7 | The name occurs as a phrase in a title or identifier. |
| alias_candidate | 5 | A title or identifier agrees with a name variant. |
| custodian_candidate | 200 | A custodian name equals a title, identifier, creator or contributor. |
| custodian_phrase | 130 | A custodian name occurs in a longer field. |
| no_candidate | 2,486 | The selected fields supplied no qualifying candidate. |

In `candidate-counts.csv` the [advanced search](https://archive.org/advancedsearch.php) query counts indexed non-collection results associated with the example ID for each of the 22 specific candidates. A zero can reflect nested collections, access restrictions or indexing gaps. The sample gives one search result identifier where available. For example, the [Chronicling America collection](https://archive.org/details/chronicling-america) returned 54,478 results. One [sample](https://archive.org/details/per_nevada-county-picayune_1888-04) refers to a newspaper issue group. Dividing a result count by a source page count would mix units.

A shared phrase can select unrelated work. Lead 223 for the Geography and Map Division matched a Special Libraries Association publication. Lead 210 pointed to a general television collection. Check the custodian and publication scope, then match stable item identifiers and exact renditions. Draw a sample from a dated source inventory before estimating overlap. Compare complete file hashes or read both copies. Keep derivatives, inaccessible files and unresolved matches separate.
