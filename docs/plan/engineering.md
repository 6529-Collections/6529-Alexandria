# Bring the computation to the collection

A 100 PB scientific collection with a complete, reusable SHA-256 inventory can require no new bulk read. A much smaller collection of millions of remote files can take months of requests. Before reserving a GPU, find out which bytes need to move and who pays to move them.

This is a proposed engineering programme. [Tito’s census](../../tools/census/README.md) and the [current verification tools](../verification.md) are the starting point. No new service, cloud account, hardware purchase or deployment follows from this plan.

## Choose the cheapest adequate evidence

| Order | Route | What to establish before choosing it |
| --- | --- | --- |
| 1 | Import a public fingerprint inventory | Match a pinned release, file version, full-byte algorithm and coverage statement. Recheck a documented sample where allowed. Keep the claim attributed to the provider. |
| 2 | Request a custodian export | Supply a field template. Ask for existing fixity logs, old signed releases, exceptions and evidence of when each digest was recorded. |
| 3 | Run inside the archive | Give the custodian a read-only tool. Use its existing disks and move only approved results. Agree on load limits and stop conditions. |
| 4 | Compute beside a cloud copy | Identify the exact region, storage tier, request pricing, network route, access authority and billing account. Read a sample before scaling. |
| 5 | Stream from an authorized endpoint | Negotiate request rate and hours. Bound retries, resume from verified checkpoints and retain no full source copy by default. Report transfer costs to both parties. |

A historical inventory can be valuable even when a new read is necessary. Preserve the older evidence separately. Record whether a digest covers the original bytes, a compressed representation, a multipart composite or one part. A bare object identifier or ETag is insufficient evidence of a full-file SHA-256.

### The 100 PB case

First ask for the snapshot inventory, object versions, checksum semantics, storage class and region. If the inventory contains suitable digests for all objects, import it and cost the inventory read, validation sample and publication. Record the fraction independently reread. Never describe the import as an independent 100 PB scan.

If 2% of bytes lack suitable fingerprints, the remaining read is 2 PB. At a sustained 10 GB/s it takes 200,000 seconds, about 55.6 hours, before retries or throttling. Reading all 100 PB at that rate takes about 116 days. Record both the number of objects and the bytes missing. A small byte gap can contain most requests.

For S3, check [AWS’s current transfer rules](https://aws.amazon.com/s3/pricing/) for the exact route. S3 lists same-region transfers to AWS services among its free transfer cases. Budget separately for requests, cold storage retrieval, restores, compute, networking intermediaries and any cross-region path. Measure costs at source and destination. A zero ingress charge here can leave a large egress bill at the archive. Reprice every run. Evaluate Azure Blob Storage, Google Cloud Storage, university clusters, local NAS and removable drives with the same method.

## A cost model a custodian can challenge

Record the observed snapshot, price date, currency, provider, payer, units, negotiated terms and confidence for each line. Show the costs borne by the host even when the network pays nothing.

| Line | Calculation |
| --- | --- |
| Acquisition | Inventory retrieval, list calls, GET and range requests, storage retrieval and restore hours |
| Transfer | Bytes over each billed leg times its unit price, including repeats, gateway and intermediary charges |
| Processing | Instances by type times billed duration, attached storage, local energy where applicable and operator time |
| Evidence | Sorting and reconciliation, manifest bytes, signing, independent checks, publication fees and replication |
| Maintenance | New or changed bytes, refresh of access terms, rechecks, storage renewals, failed mirrors and migrations |

For each option report total cost, cost per newly covered TB, per million eligible files, per million distinct fingerprints, elapsed time and recurring cost. Keep fixed and marginal costs separate. If coverage is zero, mark the ratio undefined. Publish low, central and high cases with the variables responsible for the range. Present one plan for a new census and another for a repeat.

A billion raw SHA-256 values occupy 32 GB. Serializing each as 64 hexadecimal characters plus LF takes 65 GB. The two-column film format uses 106 bytes per row, or 106 GB for a billion rows before headers. Measure actual compression, lookup index size and replication separately. Never estimate archival storage from digest width alone.

## Release an open-source hasher

Start by inventorying the network’s existing optimized implementations, their licenses, hardware requirements and published tests. Choose what to release only after comparing against a portable reference. Keep a small independently readable implementation even if the fastest backend changes. Share the same file and manifest semantics across all backends.

1. **Measure the bottleneck.** Read a representative sample with and without hashing. Track file open latency, request limits, disk throughput, CPU, memory, GPU transfers, power and errors. Separate cold reads from cached reads.
2. **Keep bytes local.** Stream once through bounded buffers. Compute approved auxiliary digests in that pass. Use hardware-accelerated CPU libraries where available. Batch independent files for a GPU only when end-to-end cost or elapsed time improves. Include device transfer, startup and idle time.
3. **Stay reproducible.** Compare CPU, GPU and reference digests on empty files, short files, multi-gigabyte files and varied buffer boundaries. Preserve the ordinary SHA-256 of each complete file. A digest over chunk digests is a different record. Compare complete output bytes after varying worker count and order.
4. **Handle interruption.** Bind checkpoints to snapshot, source version, settings and tool version. Detect changed objects before accepting results. Resume completed work, quarantine conflicting records and log every skipped file. A missing or changed version needs an explicit decision.
5. **Publish the comparison.** Give the source revision, release checksums, device and driver versions, commands, file distribution, repetitions, failure rates, costs and raw measurements. Keep CPU as the default when GPU benefits do not survive the whole pipeline.

Benchmark at least a small-file collection, a mixed collection and a large sequential stream. Compare local disks, shared storage and same-region objects. Report sustained GB/s, files/s, dollars/TB, dollars/million files, GPU seconds/TB, energy/TB and peak memory. Allocate the same read budget and use identical inputs for competing implementations. No speed claim before a second operator can reproduce it.

## A package an archive can run without Alexandria

Offer a portable command-line release first, with checksums, reproducible build instructions, sample data and an offline manual. Add a signed desktop package for smaller custodians after the command-line workflow is stable. Support Linux, macOS and Windows with the same output format. Let a volunteer with a hard drive run the tool without a wallet, hosting account or server.

| Step | Custodian experience | Acceptance test |
| --- | --- | --- |
| Inspect | Choose a local folder, inventory or authorized bucket. Review exclusions, object counts, bytes and a cost estimate. | A dry run reads metadata only and never queues a paid restore. |
| Configure | Set maximum spend, concurrency, bandwidth, hours, device and temporary storage. | An offline run makes no requests. A cloud run stops before exceeding the agreed budget. |
| Read | Mount inputs read-only. Keep checkpoints and a detailed exception ledger outside the source. | Interrupt, resume and compare against an uninterrupted run. Mutations and permission errors remain visible. |
| Review | Inspect a local report of paths, gaps, duplicates, sensitive fields and versions. | No filenames, file bytes, account identifiers or logs leave the machine by default. |
| Export | Select a public subset, optionally sign a statement and export a portable evidence package. | A second machine validates it offline. The package labels who made each claim. |
| Contribute | Send the reviewed package through an agreed channel or keep it locally. | Publication requires an explicit custodian decision. Receipt of a submission makes no claim of institutional endorsement. |

The contribution package needs a schema version, source snapshot, eligible denominator, digest scope, tool revision, options, aggregate exclusions, manifest digest and optional custodian signature. Use stable public identifiers only with permission. Keep internal reconciliation data at the institution. A reader must be able to distinguish a self-reported inventory, a witnessed run, a sample check and a complete independent reread.

## First engineering milestones

- Replay Tito’s three Prelinger serializations and the 2017 historical example from a clean checkout. Preserve the fixtures as release tests.
- Compare an existing manifest import with an authorized local read of a small public collection. Publish the missed files and the actual bill.
- Rehearse an interrupted institutional run and a fully offline personal run. Have a custodian inspect every output before sharing anything.
- Run a cost-capped cloud pilot. Give Tito a measured choice between in-place processing and remote reads for the first Internet Archive upload year. Obtain approval for the chosen route before scaling.
