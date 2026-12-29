# Public Amazon S3 inventories

On 29 December 2026 we read public object lists for ten prefixes. The [inventory](inventory.csv) counts each listed key once within its prefix, including any empty objects. Eight listings reached the end of their prefix. Leads 345 and 424 stop at 100 pages of 1,000 keys each. A prefix can contain metadata, summaries or ancillary files. The Sentinel products prefix excludes the separate tiles tree. The SpaceNet off-nadir prefix contains one sample archive.

The [header observations](headers.csv) give the URL and size of each object checked with a checksum-enabled HEAD request. The reader confirms the size against the listing and records one Base64 checksum when S3 reports a full-object value. A blank means the request returned no supported full-object checksum. We excluded ETags and composite checksums. CRC values support transfer checks. The survey did not read object bodies or recompute their checksums.

Run [reproduce.py](reproduce.py) with Python 3.12 and requests in a fresh directory. The reader follows continuation tokens up to the stated limits and checks the first nonempty keys in sorted order up to each sample cap. Live listings can change between requests. The output covers the visible current versions at observation time and excludes version history.
