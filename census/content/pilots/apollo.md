# Six Apollo 11 frames in two catalogues

On 29 December 2026 we checked six Apollo 11 frame identifiers that appeared in both NASA’s Image and Video Library and the Internet Archive. We selected these frames to test how to compare files when two catalogues use the same identifier. This selection cannot estimate coverage of NASA or any other collection.

For every pair, the byte count for NASA’s original JPEG differed from the count in the Archive’s item metadata for the corresponding full-size JPEG. We compared the file responses below. The comparison concerns these particular JPEGs. It leaves open whether another item, a web capture or an earlier version holds the exact NASA bytes. It also leaves open whether the images differ visually.

| Frame and NASA asset record | Archive record | NASA JPEG bytes | Archive JPEG bytes |
| --- | --- | ---: | ---: |
| [AS11-40-5875](https://images-api.nasa.gov/asset/as11-40-5875) | [File list](https://archive.org/metadata/AS11-40-5875) | [2,742,699](https://images-assets.nasa.gov/image/as11-40-5875/as11-40-5875~orig.jpg) | [3,584,946](https://archive.org/download/AS11-40-5875/AS11-40-5875.jpg) |
| [AS11-40-5878](https://images-api.nasa.gov/asset/as11-40-5878) | [File list](https://archive.org/metadata/AS11-40-5878) | [1,865,259](https://images-assets.nasa.gov/image/as11-40-5878/as11-40-5878~orig.jpg) | [2,950,720](https://archive.org/download/AS11-40-5878/AS11-40-5878.jpg) |
| [AS11-40-5902](https://images-api.nasa.gov/asset/as11-40-5902) | [File list](https://archive.org/metadata/AS11-40-5902) | [3,073,824](https://images-assets.nasa.gov/image/as11-40-5902/as11-40-5902~orig.jpg) | [4,177,484](https://archive.org/download/AS11-40-5902/AS11-40-5902.jpg) |
| [AS11-40-5903](https://images-api.nasa.gov/asset/as11-40-5903) | [File list](https://archive.org/metadata/AS11-40-5903) | [3,183,792](https://images-assets.nasa.gov/image/as11-40-5903/as11-40-5903~orig.jpg) | [2,855,305](https://archive.org/download/AS11-40-5903/as11-40-5903.jpg) |
| [AS11-40-5927](https://images-api.nasa.gov/asset/as11-40-5927) | [File list](https://archive.org/metadata/AS11-40-5927) | [2,599,856](https://images-assets.nasa.gov/image/as11-40-5927/as11-40-5927~orig.jpg) | [2,999,961](https://archive.org/download/AS11-40-5927/AS11-40-5927.jpg) |
| [AS11-40-5948](https://images-api.nasa.gov/asset/as11-40-5948) | [File list](https://archive.org/metadata/AS11-40-5948) | [4,233,240](https://images-assets.nasa.gov/image/as11-40-5948/as11-40-5948~orig.jpg) | [3,796,263](https://archive.org/download/AS11-40-5948/AS11-40-5948.jpg) |

## How to repeat the check

Use the [NASA asset endpoint](https://images.nasa.gov/docs/images.nasa.gov_api_docs.pdf) with a lowercase identifier. Select the URL ending in `~orig.jpg` and use HTTPS. For the Archive use the uppercase identifier to request the record. Take the filename exactly as supplied in `files`. For example, frame 5903 has a lowercase filename and frame 5878 an uppercase filename. A request with the wrong case can return HTTP 404 even when the file is available.

For each of the twelve JPEG links above, follow redirects, require HTTP 200, check that the response is a JPEG and hash the entire file without decoding or resaving the image. The SHA-1 we calculated for each Archive JPEG also matched the SHA-1 in its corresponding file list. The SHA-256 values below come from our reads. The first line in each pair is NASA’s file.

```text
119ab3d6b26f85394bad802853824dfb5e0d86456b2b1357270764a6f8bbfd57  NASA 5875
91cecb946a16618bf9237c1f180f62ab11c1dbe81760da33994b1ff7f3e40c02  Archive 5875
27dd6fbda54fedf594c179852cc56f6bae454e34abeaf6b3cdb0ce9aeacb1d3b  NASA 5878
3ff6f3d4debedb73ed3a9783055da005d58d7031f5d559d8e6f8c0370bc93991  Archive 5878
764e6b33450030f37a65ada6b3a76adc91030f80c7ee642ff75ed3930750101d  NASA 5902
3622d216d03baf5fa5740d8b79bb324bc82e01c454c17c4c55faa45a64ac1ab8  Archive 5902
e34e716f1dd66040e9fd89454f3a390b11ecd9619321b963b0b7631dffe32021  NASA 5903
d8e682fcfdddfb646085a7aeed73921d44f48adb5a16b771d2f75f5b26205ef4  Archive 5903
cb240465a122bb9ab3531b315f40ae6297ae42250a17439c1cf63734418b95c4  NASA 5927
c44d49cafcfe7df3d96682059ed1c11bdfaf036e376db678b00f928bb30651fa  Archive 5927
9156d706510a8d6d5471dbd087ee5251cfceb78af56442f3762481bfd9aa3567  NASA 5948
fc852febac7515d0a278021d28e1123544aa2d29b18768b47f15d90de745890a  Archive 5948
```
