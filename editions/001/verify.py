"""Reconcile Alexandria issuance and primary sales from the saved public figures."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
PRICE = D("0.06529")
STATS = "https://api.6529.io/api/memes-mint-stats/593"
REDEEMED = "https://api.6529.io/api/subscriptions/memes/593/count"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(online=False):
    stats = json.loads((HERE / "mint.json").read_bytes(), parse_float=D)
    raw = (HERE / "issuance.tsv").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == "17e42b928e7442a5f400c1d2a0e57ff7d3b34fad9bf0f995c5a3c47340e925f5", "issuance table changed")
    rows = list(csv.DictReader(raw.decode().splitlines(), delimiter="\t"))
    require(len(rows) == len({r["transaction"] for r in rows}) == 65, "transaction count")
    copies = Counter()
    for row in rows:
        copies[row["method"]] += int(row["copies"])
    require(copies == {"ClaimMint": 34, "ClaimMintBatch": 82, "ClaimMintProxy": 30,
                       "airdrop": 164}, "issuance breakdown")
    require(stats["id"] == 593 and copies.total() == 310, "card or supply")
    require(copies.total() - copies["airdrop"] == stats["mint_count"], "mint count")
    subscriptions = stats["subscriptions_count"]
    require(subscriptions == 87 and copies["airdrop"] - subscriptions == 77, "subscriptions")
    paid = stats["mint_count"] + subscriptions
    gross = paid * PRICE
    require(paid == stats["total_count"] and gross == stats["proceeds_eth"], "gross")
    artist = gross / 2
    require(artist == stats["artist_split_eth"], "artist share")
    require(stats["artist_split_usd"] * 2 == stats["proceeds_usd"], "USD split")
    if online:
        with urlopen(STATS, timeout=30) as response:
            actual = json.load(response, parse_float=D)
        require(all(actual[k] == v for k, v in stats.items()), "6529 mint statistics changed")
        with urlopen(REDEEMED, timeout=30) as response:
            claim = json.load(response)
        require(claim["token_id"] == 593 and claim["count"] == subscriptions, "redemptions")
    print(f"{paid} paid, {copies.total() - paid} unpaid, {gross} ETH gross")
    print(f"Artist {artist} ETH, planned work {artist * D('0.8')} ETH, retained {artist / 5} ETH")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    verify(parser.parse_args().online)
