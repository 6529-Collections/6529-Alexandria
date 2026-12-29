# What the Internet Archive already covers

The first comparison asks which evidence another collection adds to the Internet Archive. The answer depends on the file, representation and date. A Wayback capture of a museum page can preserve its label and a thumbnail while leaving the full image, infrared study and conservation history elsewhere.

## Candidate baselines

These are assignments for the first study. Inclusion here makes no claim that the provider holds the original bytes, publishes a usable inventory or permits bulk access.

| Material | Sources to investigate | First distinction to make |
| --- | --- | --- |
| Archive items | Internet Archive collections and historical catalogues | Archive-supplied checksums, independently read bytes and dated evidence |
| Web history | Wayback Machine, Common Crawl | Crawl container, individual response, page assets and rendered page |
| Shared cultural material | Wikimedia Commons, Wikipedia, Wikisource | Original upload, derivative, revision and text dump |
| Books | HathiTrust, Google Books, Project Gutenberg, WorldCat | Bibliographic description, scan, OCR, edition and downloadable text |
| Museum and library discovery | Europeana, Digital Public Library of America | Aggregated descriptions, media previews and links back to the holding institution |
| Scholarship | OpenAlex, Crossref, DataCite, PubMed Central, arXiv, Zenodo | Identifier, paper version, supplement, research data and complete file |
| Software | Software Heritage | Source tree, revision, archived source file and distributed binary |

For each baseline, publish the discovery method, query or export revision, identifier rules, access conditions, coverage dates, known omissions, hash algorithms and public reproduction steps. Treat aggregator results as leads until the underlying representation is established.

## Three comparisons

1. **Byte overlap.** Compare the same byte representation with a compatible full-file fingerprint. Count the intersection once across the union of baselines. Preserve every independent custodian and date. Historical SHA-1 links remain a separate class until a current read or suitable SHA-256 inventory establishes a match.
2. **Content overlap.** Link other scans, resolutions, translations, conversions and editions. Preserve the distinction between a shared work and identical bytes. Do not subtract alternate representations from the cost of reading unique files.
3. **Historical overlap.** Link independently created accounts of a shared event or object. Two newspapers covering the same election can each add historical evidence.

For a collection snapshot report exact, substantial or partial file coverage with a fraction and a denominator. Use “substantial” only with an explicit threshold stated before sampling. Also record derivative, webpage and metadata coverage separately. “No known coverage” needs a dated, reproducible search with no matches. “Unknown” means the search or comparison was inadequate. A catalogue miss alone cannot establish absence.

## Work through a pilot

Suppose a custodian lists 1,000 eligible files. Two aggregators match 600 and 300 with 200 in common. The union is 700. Of the remaining 300, investigators inspect 180 and find only alternate representations. They cannot examine 120. Report 700 confirmed matches, 180 files with derivative evidence only and 120 unresolved. Do not claim that all 300 are unique. Count any previously unrecorded dates or custodians even among the 700.

For the [2017 calendar](../../../historical/2017/README.md), the unit committed to Bitcoin is a digest. Preserve the link to the catalogue record that names the file. A proof for a crawl container still requires the container and a reproducible extraction to support a claim about one response inside it.
