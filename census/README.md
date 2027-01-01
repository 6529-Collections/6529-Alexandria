# Census of the human record

Tito Jankowski’s Alexandria begins with a question about one file. The census asks which files to seek next. Its unit is a collection with a definable scope, a custodian, an access method and a date of observation. One institution can have hundreds of such collections.

A Jordanian school textbook, a regional newspaper and the conservation history of a painting can each preserve something a global catalogue misses. Research begins both with a place and with a subject. We expect the two routes to find some of the same material. Where they disagree, investigate what each route missed.

The [latest recheck](research/recheck/README.md) covers 789 unresolved leads and 74 separate size measurements.

The [access and attribution checks](research/access/README.md) test 46 routes and revisit 460 possible matches. They include instructions for exporting all 2,838 leads.

The [public inventories](research/inventories/README.md) cover storage listings and release manifests. The accompanying search revisits the 1,190 leads left open in the size survey.

The [size and checksum survey](research/scale/README.md) revisits 2,733 leads. It includes file lists, measured releases and transfer estimates.

The [verification register](research/verification/README.md) follows all 2,838 leads and proposes [ten tests](research/verification/priorities.md) in order of priority.

Read the [first survey](research/first-round.md) for measured results, source pilots, a capacity model and an offline tool for custodians.

## Working structure

As records arrive, put research content under `content/`. A single record owns each fact. Country pages, subject pages and reports can point to it or derive their totals from it.

```text
census/
  methodology/             Definitions, evidence rules, ethics and priorities
  content/
    baselines/             Aggregators and coverage by snapshot
    institutions/          Custodians, public contacts and access terms
    collections/           Canonical records, scope, counts and versions
    geography/             Places, historical jurisdictions and relationships
    domains/               Subject vocabulary and cross-references
    historical-evidence/   Earlier receipts, sources and confidence
    economics/             Dated prices, observations and benchmark inputs
  schemas/                 Machine-readable contracts for records
  tools/                   Ingestion, validation and report generation
  tests/                   Examples and rejection cases
  research/                Assignments, reviewer instructions and open questions
  reports/                 Generated coverage, priority, cost and annual reports
```

Keep evidence and the source of each estimate with the content so that a custodian can mirror it without the research workflow. Preserve stable identifiers across renames. Store translations alongside original names. Keep the history of mergers, splits and corrections. Never silently reuse an identifier.

## First release

1. Agree on the [record and assessment method](methodology/README.md). Write a small set of examples before freezing a schema.
2. Establish [aggregator coverage](content/baselines/README.md). Run the [pilot](research/README.md) and compare the two research routes.
3. Write schema checks for units, sources, rights, unknown values and duplicate identifiers. Generate a report from a clean checkout. Have a second researcher reproduce the totals with the same inputs.
4. Publish a versioned manifest of the content, schemas and reports. Each number needs a path back to its source. Correct an error with a new version and a reference to the old one.

## The State of the Human Record

For an annual edition, publish the number of documented collections, files and bytes by region, language, domain and period. Distinguish physical holdings, digitized objects, accessible files, unique fingerprints and records with independently checked dates. Give a lower bound for confirmed coverage, a range for estimated coverage and the size of the unmeasured group where known. Leave a percentage blank when its denominator is unknown.

Show which records are most at risk, which are missing independent copies and which need only an institutional export. Model what $10,000, $100,000, $1 million and $10 million can add. For each budget show a concrete set of collections, incremental coverage after overlap, recurring costs and the assumptions that most affect the answer. Identify projects that require access agreements even at the highest budget.
