# How to describe and assess a collection

A library can report a million catalogue entries and still have no public scans. A digitized newspaper can have one record per title, issue, page or image. Preserve the institution’s own units. Document the conversion before combining two counts.

## Proposed record contract

Use one stable collection ID with dated snapshots. Give each observation its own source and evidence class. Do not replace an older measurement with a newer estimate. A field with no evidence stays unknown. Use zero only for a measured absence.

| Group | Record for each snapshot |
| --- | --- |
| Identity | Local and translated names, custodian ID, parent collection, public URL, persistent identifiers, snapshot date, version and collection boundaries |
| Significance | What a researcher can learn here, who the record concerns, who is missing, source languages, relevant dates and subject terms |
| Geography | Custody location, places depicted, historical jurisdictions and communities represented, each as separate relationships |
| Scale | Works, catalogue records, digitized objects, files, distinct byte strings, bytes, file formats, size distribution, growth, digitized share and the denominator for each share |
| Access | Catalogue, API, bulk export, dump, IIIF, OAI-PMH, cloud bucket or onsite read. Record location, authentication, pagination, request limits, fees, conditions, license and institutional contact channel. |
| Integrity | Algorithm, file or part, original or derivative, byte encoding, source of fingerprint, published or internal, inventory date, signature, version history and timestamps |
| Overlap | Aggregator, comparison snapshot, eligible denominator, exact file matches, alternate representations, missing and unknown counts, matching method and sample design |
| Economics | Existing usable digests, bytes still to read, storage class and region, operations, compute, transfers, publication, copies, annual refresh and who pays each cost |
| Decision | Value scores with reasons, practical constraints, recommended next action, reviewer and date for another check |

Each observation needs a URL or public catalogue reference, date observed, source’s own date, units, method, confidence and material limitations. Classify it as measured, reported by the institution, derived from stated inputs or estimated from a sample. Keep a short quotation in the original language when interpretation matters. Attribute translations. Where a source can change, preserve a permitted snapshot or its digest and retrieval instructions.

Record exact byte counts as integers. One TB means 10¹² bytes and one PB means 10¹⁵ bytes. Retain the original unit if the provider leaves its convention unclear. For a sample, record the frame, strata, random seed, sample counts, refusals and uncertainty interval. Separate a bounded estimate from a number with no defensible upper limit.

## Assess importance independently of cost

Score each dimension from 0 to 5. A 0 needs evidence that the dimension does not apply or adds no value, 3 indicates a substantial documented contribution and 5 requires an exceptional case explained in writing. Leave unknown dimensions unscored. Report a low and high total by substituting 0 and 5 for missing scores. For each dimension multiply the score by its weight and divide by five. The maximum total is 100.

| Dimension | Weight | What merits investigation |
| --- | ---: | --- |
| Historical and social significance | 20 | How much would an account of the people or period lose without this record? |
| Uniqueness | 20 | What survives here that a baseline or independent custodian lacks? |
| Urgency | 15 | Is a site closing, a format disappearing or an inventory about to change? |
| Evidentiary value | 15 | Would a verified date settle a consequential question? |
| Cultural and geographic contribution | 15 | Which underrepresented histories or languages gain evidence? |
| Breadth and depth | 10 | Does the collection cover a period continuously or document a subject closely? |
| Provenance | 5 | Can a reader trace custody and the relationship to the source? |

Have a local reviewer and a subject specialist explain differences before ranking. Publish the sensitivity of the order to uncertain scores. Review the weights after the pilot. Size, fame and convenient access confer no automatic priority.

## Decide what to do

Assess permission, cost range, elapsed time, readiness, staff burden and confidence separately. Begin important feasible reads. Develop partnerships for important difficult reads. Automate inexpensive secondary work when it displaces no higher priority. Defer the remainder with reasons. Maintain an emergency list for imminent losses with an owner and next review date. Urgency never overrides restrictions.

Before reading or publishing, consider children, medical records, living people, vulnerable communities, restricted cultural material and sensitive sites. A digest can disclose membership to someone who already has a copy. Obtain the relevant custodian and community decisions before making an irreversible public record. Where that is inappropriate, withhold identifiers, reduce the scope or decline the collection. Explain the decision without revealing the protected information. Keep access credentials, confidential correspondence and restricted inventories outside the public census.

## Time and corroboration

Keep separate dates for creation, digitization, catalogue entry, first observed availability and independently verified publication. An old checksum in a current export is an institutional claim about the past. To establish an earlier date independently, recover the original manifest or proof and verify what the dated record commits to. If only a digest survives, say so. A later SHA-256 read cannot retroactively improve the method used in 2017.
