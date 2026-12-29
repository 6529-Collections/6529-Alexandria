# How much of a collection needs another read?

Run [the calculator](capacity.py) with Python 3.11 or later from this directory. It reads local settings and prints the assumptions and estimates as JSON. The [tests](test_capacity.py) check the arithmetic and limiting rates.

```sh
python capacity.py
python test_capacity.py
```

## A hypothetical 100 PB collection

Assume a billion files, one request per file, a 106 GB inventory and decimal units. All prices and sustained rates below are illustrative. Replace them with measurements and dated quotes before committing resources.

| Route | What limits the read | Total hours | Estimated USD |
| --- | --- | ---: | ---: |
| CPU at the archive | CPU | 2,777.81 | 5,957.73 |
| GPU at the archive | Storage | 1,388.92 | 8,735.51 |
| Remote CPU | Link and CPU | 2,777.81 | 2,005,957.73 |
| Remote GPU | Link | 2,777.81 | 2,017,068.85 |
| Import existing inventory | No source read | 0.03 | 2.18 |

At 80 Gbit/s the link carries 10 GB/s. Moving 100,000,000 GB takes 10,000,000 seconds. Egress at $0.02/GB adds $2 million. The CPU can keep up at 10 GB/s. The 40 GB/s GPU has to wait for the same link. At the archive, a 25 GB/s device transfer and 20 GB/s storage limit the GPU to 20 GB/s. It finishes in half the time and costs more at $6/hour versus $2/hour for the CPU.

An import retains the custodian’s claim. First confirm that the manifest covers the right snapshot, versions and full file bytes. The $2.18 covers one manifest request, transfer and 106 seconds of CPU validation under the assumptions below. Independent verification of source files requires a separate read.

## Change the assumptions

For a 2 PB gap requiring 900 million requests, save this JSON as `gap.json` and run `python capacity.py --config gap.json`. Omitted fields keep their example values.

```json
{
  "reuse_read_pb": 2,
  "reuse_requests": 900000000,
  "ingress_usd_gb": 0.01,
  "retrieval_usd_gb": 0.001
}
```

The remote GPU route reads the gap in 200,000 seconds at 10 GB/s. At 10,000 requests per second, the calls need 90,000 seconds and overlap the transfer. Include validation samples in the gap totals. Track the number of requests separately from the share of bytes.

## Accounting boundaries

- Rates ending in `_gbs` use GB/s. The network setting `link_gbps` uses Gbit/s. The read time is the longest of the storage, request, compute and applicable transfer times. CPU and GPU rates cover the whole allocated fleet. The GPU hourly price includes its host.
- Each route then transfers one manifest and validates it at 1 GB/s. The manifest incurs one request by default. The model charges $0.40 per million requests, zero ingress and retrieval, and zero fixed publication fees by default. Retrieval applies to source bytes only. Ingress and egress apply to the manifest plus any remote source bytes.
- Per TB and per million files use the complete snapshot as denominator. A zero denominator produces `null`. Measure incremental coverage independently before comparing projects.
- The calculation assumes steady, overlapping stages and continuous billing. Budget separately for preparation, sorting, retries, restores, intermediaries, staffing, storage, copies and future maintenance. The model makes no claim about permission to read or publish.
