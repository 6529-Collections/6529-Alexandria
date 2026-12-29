# First survey of sources and costs

On 29 December 2026 we asked where a small transfer can establish something useful about a large collection. The strongest result came from [three Copernicus satellite catalogues](../content/pilots/copernicus.md). A 5.36 MB transfer gave us verified catalogue bytes and a list of 11,316 products totaling 10.015 TB. We still need the custodian’s help to identify the exact object versions behind those products.

## Work to do first

| Priority | Evidence | Next decision |
| --- | --- | --- |
| Check what the Internet Archive holds | [Six Apollo 11 frame IDs](../content/pilots/apollo.md) matched across two catalogues. Each pair of JPEGs differed. | On a defined collection, draw a sample before looking up matches. Measure exact bytes, derivatives and missing observations separately. |
| Find places where the data can stay put | The [AWS registry](../content/baselines/aws/README.md) has 1,514 entries at the revision examined. Many entries list storage in more than one place. | Ask which custodians have inventories with full-object SHA-256, stable versions and permission to check a sample. |
| Protect versions that a URL alone can hide | [Four institutional pilots](../content/pilots/README.md) cover newspaper text, Louvre records, German photographs and Jordanian textbooks. | Choose one dated edition per source and keep both catalogue and file identifiers. Resolve access first. |
| Measure the cost of missing digests | The [capacity model](../tools/capacity/README.md) compares remote reads, local reads and manifest reuse. The [local tool](../tools/custodian/README.md) reproduced an earlier inventory on 50.75 GB. | Measure the missing bytes and number of requests before allocating compute. Benchmark a GPU only where hashing limits the rate. |

A useful first collaboration would start with a custodian who can supply a versioned inventory, permit a small independent read and retain a second copy of the receipts. Agree on the scope and rights with the custodian. Compare the price of receiving the inventory with the cost of reading missing versions beside the archive. Keep the original inventory and later checks distinct.

## What the search covered

The [assignment ledger](assignments.tsv) lists 249 country and territory briefs, 32 subjects, 24 aggregators and institutions and 40 engineering questions. We used DeepSeek V4.1 Flash for discovery. Twenty-seven follow-up searches covered sparse responses and selected large or priority jurisdictions. The exercise produced 372 responses across 345 assignments. Researchers still need to check local names and consult people who know the collections.

Of 2,915 proposed entries, 16 failed basic checks on the structure or length of the two names. We normalized the remaining custodian and collection names with Unicode NFKC, folded case and retained letters and numbers. This left 2,838 distinct pairs of search terms. A translated name can appear twice. A shared title can merge separate collections. An institution or collection can be misidentified. These figures measure the search effort. They add no holdings to Alexandria’s published lists.

Keep unreviewed suggestions separate from the public collection records. The ledger gives each assignment’s candidate count before deduplication. Engineering assignments return design notes and have zero candidates. Verify the source, access conditions, date, unit and claim individually before promoting a lead under the [assessment method](../methodology/README.md). Leave a quantity unknown when there is no defensible estimate. The pilots above provide the first evidence for that process.
