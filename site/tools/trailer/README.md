# The Lumis trailer

19.5 seconds, 1080p, 60 frames per second. Filmed frame by frame from the website's own 3D phone, running the real app's screens. The film on the website is `site/assets/video/lumis-trailer.mp4`, a smaller copy (6.5 Mbit/s) of the full one.

Needs Node 22, Chrome, an ffmpeg with `h264_nvenc`, and the site running: `python site/tools/serve.py 8090`. From this folder:

    node render.mjs --sheet look.jpg --times 1,3,5          # a quick look at some moments
    node render.mjs --out picture.mp4 --ffmpeg ffmpeg.exe   # the picture (about 4 minutes)
    python music.py music.wav                               # the sound (needs numpy)
    ffmpeg -i picture.mp4 -i music.wav -map 0:v -map 1:a -c:v h264_nvenc -preset p7 -tune hq -rc vbr -b:v 14M -maxrate 24M -bufsize 28M -c:a aac -b:a 256k -movflags +faststart lumis-trailer.mp4

- `shots.js`: the cut. Camera poses, taps, words and numbers, with their times. Every cut lands on a beat (0.5 s).
- `film.js`: the stage. `clock.js`: a clock that only moves when the film says so. `render.mjs` and `cdp.mjs`: Chrome and the encoder.
- `music.py`: the soundtrack, made from scratch, so it needs no license.

The numbers are the report's: 69.4% on 121 phone photos (6.6), 4.1 s median, 91.8 usability score from 21 people (6.12), 73 clinics. Change them here if the report changes.

The skin photo is from the SCIN dataset (Ward et al., 2024), cropped and resized, under the SCIN Data Use License: https://github.com/google-research-datasets/scin/blob/main/LICENSE . Keep that credit in the film and put the link in the caption wherever it is posted. Map: © OpenStreetMap contributors.
