# Quartet Recovery

Eight scanned pages of Schubert’s *Quartettsatz* in C minor, D. 703, became a four-part MusicXML score. The strict pitch-and-onset F1 score was **47.04%**. The synthesized recording keeps the recognition errors audible.

[Listen and browse the score](https://dicnunz.github.io/demos/quartet-recovery/) · [Scan](data/scan.pdf) · [MusicXML](results/prediction.musicxml) · [MP3](results/performance.mp3)

[![Schubert’s Quartettsatz, original scanned score](demo/poster.png)](demo/clara.mp4)

## What matched

The [Audiveris transcription](results/freeze.json) was frozen before the [OpenScore reference](https://github.com/OpenScore/StringQuartets) was downloaded. Of 4,453 predicted note segments, 2,071 matched a reference note by staff, measure index, pitch and onset. Requiring the duration to match reduced that count to 1,874.

| Comparison | Pitch and onset F1 | Also matching duration |
| --- | ---: | ---: |
| [Strict measure index](results/metrics.json) | 47.04% | 42.57% |
| [Reference-assisted alignment](results/aligned-diagnostic.json) | 87.20% | 81.73% |

A missing measure can shift every later comparison. The second row diagnoses that effect by using the reference to pair measures. Repeated or similar passages can be paired incorrectly. Both comparisons count all 4,453 predicted and 4,352 reference segments.

## Listen offline

Open [web/index.html](web/index.html) directly in a browser. Verovio laid the recovered score out over 72 pages. Turning those pages leaves playback untouched. The recording uses only the frozen prediction, with missing measures, rhythm errors and malformed ties.

To check the score files, MP3, metrics and page controls, use Python and Node.js.

```sh
python3 scripts/verify_web.py
node tests/web_controls.cjs
```

## Reproduce

The full pipeline uses Linux x86-64, Python 3, Java compiler modules, GCC, `dpkg-deb`, Poppler, FFmpeg and 8 GB of RAM. Clone with Git to retain the prediction-freeze history.

```sh
python -m pip install -r requirements.txt
python scripts/fetch.py
python scripts/prepare.py
python scripts/notation_audio.py
python scripts/video.py
python scripts/verify.py
```

The [method](docs/method.md) covers recognition, scoring, engraving and playback. See the [source and license notes](PROVENANCE.md) for the scan, OpenScore annotations, Audiveris, Verovio and the soundfont. Original code uses the [MIT license](LICENSE).
