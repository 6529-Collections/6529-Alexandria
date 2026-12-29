# Alexandria work plan

Tito Jankowski’s [Card #593](editions/001.md) asks how a future reader can establish that a particular file already existed. The [2017 Internet Archive experiment](historical/2017/README.md) gives us a practical test. The original search interface disappeared. A copy of the calendar survived. Can a reader still find and check one photograph?

We expect Alexandria to become an ongoing workstream of the 6529 Network Museum, with Tito leading the artistic and archival work. This plan proposes how the Museum and the wider network can support him. The first card funds the scope in its action plan. Later editions, infrastructure spending and institutional agreements each need a separate decision.

## Start with the artwork

A collector can still look at a Meme Card long after the last person who remembers a particular Ethereum transaction has gone. Each release needs a path from a work that people collect to the record they can verify. The artwork can change from one edition to the next. The evidence for a particular list must stay the same.

We propose starting the first demonstration with Card #593 and one frame from *Lost Landscapes of Detroit*. A reader follows the card to the list, finds the file and compares Tito’s 2026 receipt with the older Bitcoin record. The [publication design](docs/plan/publication.md) sets out how to make that path survive the loss of the website and how to test it before a new mint. The existing card remains unchanged.

## Work in order

These are proposed responsibilities. Tito sets collection priorities and the artistic direction. Contributors bring research, introductions and independent copies. The engineering team supplies the tools and measures the cost. Each archive decides what it permits. The Museum records its own decisions.

| Stage | Work and lead | Evidence needed to advance |
| --- | --- | --- |
| 1. Recover a historical record | Engineers reconstruct OpenTimestamps evidence. A second reader checks the result. | A small portable proof, reproducible source path, independently checked Bitcoin block and an account of missing evidence |
| 2. Establish the baseline | Researchers map the Internet Archive and other large aggregators. | A dated [coverage study](census/content/baselines/README.md) with exact matches, derivatives, gaps and unknowns at collection level |
| 3. Test the census | Local researchers and domain specialists examine the same pilot independently. | Reviewed [collection records](census/methodology/README.md), clear units, quantified uncertainty and a reconciliation of disagreements |
| 4. Reduce the cost of a read | Engineers and willing custodians compare manifest import, local processing and approved remote reads. | A [reproducible benchmark](docs/plan/engineering.md), a tool an archive can run without us and a costed proposal for one upload year |
| 5. Deliver the first annual record | Tito and participating custodians select the earliest feasible Internet Archive video year. | The [publication procedure](docs/publication.md), an independently repeated check, gaps and spending reported against the card |
| 6. Connect the edition | Artists, contract maintainers and Museum stewards test the route from a token to its evidence. | Recovery from a token on a clean machine, with the original website unavailable, before production publication |
| 7. Extend coverage | Tito selects further work from the reviewed census. | A public account of marginal coverage, budget, rights and stewardship for each proposed edition |

Stages 1 through 4 can proceed together. Start the token recovery rehearsal on existing public records while the census grows. A first release needs neither a complete world census nor a new website. The proposed future home is under the [Network Museum](https://6529.io/museum/network) at `/museum/network/alexandria`.

## Keep the records distinct

The [census](census/README.md) describes the opportunity. The [collection register](collections/README.md) records what Tito and contributors have read, published or reported. The [specification](SPECIFICATION.md) describes rules a second implementation can exercise. Each [edition](editions/001.md) connects a work of art and its funding to the resulting evidence.

Keep research candidates out of the published collection count. Preserve the annual census itself. Release the underlying records, methodology, change history and manifest together so that next year’s totals can be checked against this year’s data.

## Decisions for the first review

- **Tito and the archive.** Which inventory and upload date field define the first year? Can the archive export existing digests or permit a local run? Which omissions prevent a year from being described as complete?
- **Tito and the Museum.** Which work tells the story of that release? Who agrees to keep independent copies and review the account of costs?
- **Engineers.** Can a reader recover the evidence from a token without knowing a registry address in advance? What does each network confirm, and what fails if a storage provider leaves?
- **Researchers.** Which important collections add the most evidence beyond the aggregators? Where does the answer depend on an assumption we can test cheaply?
