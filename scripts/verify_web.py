"""Check the offline score, recording and metrics against the saved transcription."""

if not __debug__:
    raise SystemExit("Verification requires assertions. Run Python without -O, -OO or PYTHONOPTIMIZE.")

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
RESULTS = ROOT / "results"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score_data():
    sources = json.loads((WEB / "sources.json").read_text())["sources"]
    for record in sources:
        assert digest(ROOT / record["source"]) == record["sha256"], record
        if "asset" in record:
            assert digest(WEB / record["asset"]) == record["sha256"], record

    pages = [row["asset"] for row in sources if row["source"].endswith(".svg")]
    assert pages == [f"assets/page-{n:02}.svg" for n in range(1, 73)]
    assert digest(WEB / "assets/performance.mp3") == digest(RESULTS / "performance.mp3")
    freeze = json.loads((RESULTS / "freeze.json").read_text())
    assert freeze["reference_accessed"] is False
    for filename, sha in freeze["files"].items():
        assert digest(RESULTS / filename) == sha
    assert digest(ROOT / "data/scan.pdf") == freeze["input_sha256"]
    performance = json.loads((RESULTS / "performance.json").read_text())
    assert performance["parts"] == len(freeze["parts"]) == 4

    scores = {}
    for label, filename in [("strict", "metrics.json"), ("aligned", "aligned-diagnostic.json")]:
        metrics = json.loads((RESULTS / filename).read_text())
        assert digest(ROOT / "data/reference.musicxml") == metrics["reference_sha256"]
        scores[label] = {}
        for name in ["pitch_onset", "pitch_onset_duration"]:
            result = metrics[name]
            assert (result["predicted"], result["reference"]) == (4453, 4352)
            f1 = 2 * result["matches"] / (result["predicted"] + result["reference"])
            assert abs(result["f1"] - f1) < 1e-12
            scores[label][name] = result["f1"]
    return dict(pages=pages, bpm=performance["quarter_bpm"], **scores)


def check(write):
    data = score_data()
    target = WEB / "data.js"
    if write:
        target.write_text("window.SCORE=" + json.dumps(data, indent=2) + ";\n")
    raw = target.read_text()
    assert raw.startswith("window.SCORE=") and raw.endswith(";\n")
    assert json.loads(raw.removeprefix("window.SCORE=").removesuffix(";\n")) == data
    html = (WEB / "index.html").read_text()
    for url in re.findall(r'(?:src|href)="([^"]+)"', html):
        if not url.startswith(("https:", "#")):
            assert (WEB / url).is_file(), url
    for script in ["data.js", "app.js"]:
        subprocess.run(["node", "--check", WEB / script], check=True)
    print("Verified 72 engravings, MP3, frozen scores and both F1 comparisons.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate web/data.js from the pinned results.")
    check(parser.parse_args().write)
