# Cultural and library sources

On 29 December 2026 we checked [43 candidate IDs](culture.csv) against institutional reports and machine-readable services. Some IDs refer to the same source. The scope, unit and qualification belong together. Read the notes before using a count. The figures for an entire institution and its subsets overlap. A historical estimate, a lower bound and a measured snapshot answer different questions. The public descriptions and search indexes can change.

We used the [Smithsonian metadata index](https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/index.txt) and read each of its 37 unit indexes. We joined the resulting paths to a public S3 ListObjectsV2 listing under the metadata/edan/ prefix. The listing also contained unreferenced paths. Only the 9,472 indexed data files contributed to the 46,994,146,341 bytes. All reported full-object CRC64NVME as the checksum algorithm. We did not obtain or verify those checksum values. A file holds many metadata records. This sum excludes the media.

The Met measurements cover the exact JSON responses listing identifiers. The SHA-256 values identify those responses. The separately reported CSV digest comes from a Git LFS pointer at a pinned revision. The German National Library figure measures the compressed title data using the published directory count and HTTP Content-Length. Other byte estimates identify their institutional sources and dates in the table. Decimal conversions use one trillion bytes per TB and one thousand TB per PB. Blank fields remain unknown.

The checks establish no file-level overlap with the Internet Archive. They confer no permission to retrieve or publish underlying works. For each candidate, review its terms and match actual file versions before deciding on a read.

The [additional checks](extra.csv) cover fifteen further observations, including web archive estimates, scientific releases and a third-party parliamentary derivative. The published scope takes precedence over the working name.

We also [read the Met CSV twice](met.md) and compared its 504,020 IDs to two complete API responses. The table keeps the original ID response as its measurement scope.
