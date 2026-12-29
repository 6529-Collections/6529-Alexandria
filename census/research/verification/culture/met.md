# One extra object at the Met

On 29 December 2026 we read [MetObjects.csv](https://media.githubusercontent.com/media/metmuseum/openaccess/458df4faa08b38e44f80d36396c7153914f7e15a/MetObjects.csv) twice at revision `458df4faa08b38e44f80d36396c7153914f7e15a`. Both reads matched the [Git LFS pointer](https://api.github.com/repos/metmuseum/openaccess/contents/MetObjects.csv?ref=458df4faa08b38e44f80d36396c7153914f7e15a). It gives 341,515,241 bytes and SHA-256 `efa7b5a4036bac0d28d416f749d144c635a9fe81fee4c61c94e3670ed8031329`. We parsed 504,020 data rows with 54 columns and one distinct object ID per row.

The [live API](https://collectionapi.metmuseum.org/public/collection/v1/objects) returned 504,021 distinct IDs. It contained every CSV ID plus [983866, *Fresh Eggs*](https://collectionapi.metmuseum.org/public/collection/v1/objects/983866). The two sources describe different releases or views. This comparison cannot establish when or why that difference arose.

## Two questions about the same response

Did we receive the same bytes? Two decoded API bodies each occupied 3,442,638 bytes. Their SHA-256 values differed.

| Response | SHA-256 |
| --- | --- |
| Earlier | `50f491c11eae87d3ba09da2f739945ea68f09df1f62ebbff07d8da26cccd0730` |
| Later | `292584897e343f23b935addef27f2bc69c370b4d5cd5c294a3b36fcc9c1bb08a` |

Did the membership change? We compared every integer ID. The two arrays differed at 497,889 positions but contained the same set. Sort unique IDs numerically and encode each in ASCII decimal with a final LF on every line. Both API responses give SHA-256 `3150060f560b3c3db44e5f2e4599343b87c4ad05396018711c678e64ba4e5acd` under that rule. The CSV IDs give `ded7257405e48e47c29625fca4e887ca0a6f192aa25c7f37594a4837d3da484b`.

## Repeat the comparison

Save the pinned CSV and one or more complete API responses outside the repository. Run the [reader](met.py) with Python 3.11 or later from this directory. The current API can change.

```sh
python met.py MetObjects.csv first.json second.json
```

The published digest can identify the exact CSV. The sorted digest answers a narrower question about membership. Neither dates a museum object, authenticates an image or detects edits to a field omitted from the list of IDs. Preserve the original response digest beside any deliberately normalized version.
