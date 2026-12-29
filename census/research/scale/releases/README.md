# Release evidence

The 20 candidate IDs in `releases.csv` represent 16 distinct observations. HathiFiles, NARA and Harvard Dataverse each occur under multiple IDs. Use one row per scope when counting packages. The Figshare file demonstrates checksum availability for one deposit. Its size says nothing about the rest of Figshare.

The [OpenAIRE deposit](https://zenodo.org/records/23496168) lists 70 files. The file names, lengths and publisher MD5 values appear in `openaire.tsv`. NARA’s two public ZIP objects return CRC64NVME values when the HEAD request asks for checksum mode. These values support transfer checks. We did not read the payloads or recompute their checksums. Blank checksum fields mean the observation did not establish a checksum.

Run `python inventory.py` from this directory with Python 3.12 and Requests installed to refresh the table and manifest. The script reads public metadata and file headers listed in `sources.json`. Live repository counts and mutable downloads can change. The CC-NEWS estimate uses the rounded figure in the [2026 index](https://data.commoncrawl.org/crawl-data/CC-NEWS/2026/index.html). The script checks the path count against the saved figure. TB means one trillion bytes.
