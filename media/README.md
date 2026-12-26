# Media

The Media panel on the site (the "Media" tab on the right edge) plays these files. Any tab whose file is
missing shows a "coming soon" placeholder instead.

| Tab     | File | Size | Encoding |
|---------|------|------|----------|
| Video   | `Lobby_Intelligence__The_Risk_Runners.mp4` | 17 MB (from 43 MB) | H.264 CRF 28, 1280x720, AAC 64 kbps mono, faststart |
| Podcast | `The_Algorithm_That_Predicts_Geopolitical_Chaos.m4a` | 7.9 MB (from 11.5 MB) | AAC 64 kbps mono, 15:45, faststart |
| Slides  | `slides/01.jpg` ... `12.jpg` | 1.9 MB total | 1344x756 JPEG, quality 82 |
| Slides  | `RiskRunners_Lobby_Intelligence.pdf` (download link) | 1.9 MB (from 13.9 MB) | the 12 slide JPEGs as PDF pages |

`poster.jpg` is the video's frame at 0:12, shown before it plays.

Uncompressed originals live in `media/originals/`, which is git-ignored.

## Re-encoding new versions

    ffmpeg -nostdin -i originals/VIDEO.mp4 -c:v libx264 -preset slow -crf 28 -tune stillimage -pix_fmt yuv420p \
      -c:a aac -b:a 64k -ac 1 -movflags +faststart VIDEO.mp4
    ffmpeg -nostdin -i originals/PODCAST.m4a -c:a aac -b:a 64k -ac 1 -movflags +faststart PODCAST.m4a
    pdftoppm -jpeg -jpegopt quality=82 -scale-to-x 1344 -scale-to-y 756 originals/DECK.pdf slides/s   # then rename s-01.jpg -> 01.jpg
    python3 ../tests/jpgs_to_pdf.py DECK.pdf slides/*.jpg
    ffmpeg -nostdin -ss 12 -i VIDEO.mp4 -frames:v 1 -q:v 4 poster.jpg

File names and titles are set at the top of `pipeline/media.js`; change them there and run `python3 -m pipeline.publish`.
