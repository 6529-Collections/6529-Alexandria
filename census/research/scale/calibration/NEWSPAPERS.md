# Newspaper pages and OCR text

On 29 December 2026 we read [Internet Archive item metadata](https://archive.org/developers/metadata.html) for 14 digitized newspaper issues. The [manifest observations](newspapers.csv) report lengths and SHA-1 values for two derivatives per issue. No images or text files were downloaded. We did not independently verify these checksums.

| Content | Reported bytes for 14 issues | Bytes per page across 273 page files | Smallest and largest issue means, bytes per page |
| --- | ---: | ---: | ---: |
| Single Page Processed JP2 ZIP | 1,792,251,065 | 6,565,022.22 | 492,250.61 to 24,554,656.81 |
| Plain OCR text, file ending in _djvu.txt | 4,836,733 | 17,716.97 | 1,287.20 to 49,241.00 |

We chose examples published in 1850, 1900, 1940, 1954 and 1980 from Archive newspaper search results with processed JP2 packages. The [reader](newspapers.py) fixes the 14 identifiers. Run it with Python 3.11 or later from this directory to check the current manifests.

```sh
python newspapers.py > new.csv
```

Divide each issue’s ZIP byte length by its listed filecount. This treats each packaged JP2 file as a page, which can include blank images or inserts. For text divide the issue’s plain OCR byte length by the same denominator. Neither checksum identifies any one page. The pooled means divide total bytes by total page files. They include ZIP overhead for images and any page separators for text.

For one million comparable page files, the pooled scenario gives about 6.565 decimal TB of JP2 ZIP files and 0.017717 TB of plain text. Use the two estimates separately. Exclude original scans, other derivatives, indexes and preservation copies. Only use a count of comparable page images. A count of titles, issues or search results needs a separate page inventory.

The two Chicago issues account for most of the image bytes. Scan resolution, colour, microfilm, compression, page layout and OCR quality can change either rate. The observed range reflects these examples only. Replace it with a sample from the target archive before estimating actual costs.
