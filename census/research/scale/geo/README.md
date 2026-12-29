# Geography and climate measurements

We checked these sources on 29 December 2026. Each row of `geo.csv` is a specific measurement or access check against a candidate ID. Some measurements cover one file, scene, day, directory, alternate distribution or metadata query. Treat the scope and notes as part of every number. Blank cells mean unknown. No Internet Archive overlap is inferred.

20 of 29 leads have decimal TB figures. 16 use byte counts for the stated scope, including one JSON metadata response. The other four use rounded NOAA size labels or NASA granule metadata with an explicit binary unit assumption. Source catalogues change. No sample is extrapolated to a complete archive.

15 leads have publisher or storage checksums. Landsat rows 93, 346, 426 and 433 repeat one USGS scene as evidence for the underlying product. They establish neither AWS object identity nor EarthExplorer access. Library of Congress rows 112 and 223 repeat a format query. Avoid summing these rows. The NOAA ocean and Australian scene checks use only named files. One Australian manifest entry for nbar-contiguity.tif was absent from the listing.

`published.csv` contains per-asset digest examples in hexadecimal. ERA5 keys include the Google Cloud object generation. Its MD5 and CRC32C values come from storage metadata. S3 ETags are excluded. The three Copernicus daily CSVs link directly to the full product checksums. Their SHA-256 values were computed locally to identify the catalogue inputs. For the two British ZIP files and the Christmas Island extract the MD5 appears inline. Only the Christmas Island PBF was downloaded and independently checked against its published MD5. The Japanese tile hash is local only.

Run `python measure.py` with Python 3.12 and requests in a writable directory to generate both files. Use a fresh directory to refresh public responses. A rerun in the same directory reuses `cache/`. A source change can alter results or trigger validation. The dated Geofabrik extract can expire.
