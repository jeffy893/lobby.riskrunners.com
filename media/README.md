# Media

The Media panel on the site (the "Media" tab on the right edge) looks for these files and shows a
"coming soon" placeholder for any that are missing. Drop the files in, commit, and they appear; no code change.

| Tab     | File                                   |
|---------|----------------------------------------|
| Video   | `media/Lobby_RiskRunners_Video.mp4`    |
| Podcast | `media/Lobby_RiskRunners_Podcast.m4a`  |
| Slides  | `media/slides/01.jpg`, `02.jpg`, ... (one image per slide, counted automatically) |
| Slides  | `media/Lobby_RiskRunners_Slides.pdf` (download link; shown when present) |

`media/poster.jpg` is the video's still frame before it plays (1280x720; replace it with a frame from the video,
and match the video's orientation if it is portrait).

To export slide images from the PDF on macOS:

    mkdir -p media/slides
    sips -s format jpeg media/Lobby_RiskRunners_Slides.pdf --out /tmp/deck.jpg   # first page only; for all pages use:
    # pdftoppm -jpeg -r 110 media/Lobby_RiskRunners_Slides.pdf media/slides/s && rename to 01.jpg, 02.jpg, ...

The panel's titles are set at the top of `pipeline/media.js`; change them there and run `python3 -m pipeline.publish`.
