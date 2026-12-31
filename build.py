"""Builds go.agmikor.com: one small page per link, each with its own Google Play tag, and the QR codes for the films.

    python build.py      -> docs/ (what GitHub Pages hosts) and codes/ (PNG for the films)

The code in a film is the same on every platform, so a film's link (/2) tells WHICH FILM worked,
and the links in the profiles (/t, /y, /i) tell WHICH PLATFORM.
"""
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote
import cv2
import qrcode
from qrcode.constants import ERROR_CORRECT_M

HOST = "https://go.agmikor.com"
APP = "com.agmikor.codescanner"

# what the button says: first its label, then one line per press; the last one stays
DONT_PRESS = ["Don't press this", "Seriously?", "That's twice.", "It's a button. It does nothing.",
              "You'd scan anything, wouldn't you?", "Fine. Press it forever."]

# path: (utm_source, utm_campaign, headline, line under it, button)
PAGES = {
    # the series about Gary, the museum guard: episodes 1-5
    "2": ("video_code", "pilot2", "You did it anyway.", "Gary said don't screenshot it. One rule. One.", DONT_PRESS),
    "3": ("video_code", "gary2", "Again?", "He bought a curtain. With his own money.",
          ["I'm sorry", "No, you're not.", "You said that last time.", "Gary kept the receipt.",
           "The curtain was $40.", "Just go."]),
    "4": ("video_code", "gary3", "His kids say hi.", "They also say thanks for the idea.",
          ["Apologize to Gary", "He saw that. He's not ready.", "He's pretending to read.",
           "He's thinking about it.", "He said \"hm\".", "That's the best you'll get."]),
    "5": ("video_code", "gary4", "Even Gary did it.", "Eleven years of service. One screenshot.",
          ["Report Gary", "Gary has been informed. By Gary.", "Gary is investigating Gary.",
           "Gary found no evidence.", "Gary has been promoted.", "Case closed."]),
    "6": ("video_code", "gary5", "Gary was right.", "Kevin has been here for nine minutes.",
          ["Tell Kevin it's okay", "It's not.", "Kevin is sitting down now.", "Kevin asked about the pension.",
           "Gary brought him popcorn.", "Kevin is one of us now."]),
    # links in the profiles
    "t": ("tiktok", "bio", "You found the link.", "Gary only said not to screenshot. Well played.", DONT_PRESS),
    "y": ("youtube", "bio", "You found the link.", "Gary only said not to screenshot. Well played.", DONT_PRESS),
    "i": ("instagram", "bio", "You found the link.", "Gary only said not to screenshot. Well played.", DONT_PRESS),
}
# path: name of the PNG
CODES = {"2": "gary1", "3": "gary2", "4": "gary3", "5": "gary4", "6": "gary5"}

root = Path(__file__).parent
template = (root / "template.html").read_text(encoding="utf-8")
site, codes = root / "docs", root / "codes"
for d in (site, codes):
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(exist_ok=True)  # the folder itself survives while a local server runs in it


def sentences(line):
    return " ".join(f'<span class="s">{x}</span>' for x in re.split(r"(?<=[.!?]) ", line))


def page(source, campaign, title, line, button):
    ref = quote(f"utm_source={source}&utm_campaign={campaign}", safe="")
    url = f"https://play.google.com/store/apps/details?id={APP}&amp;referrer={ref}"
    return template.replace("{{PLAY}}", url).replace("{{TITLE}}", title).replace("{{LINE}}", sentences(line)) \
        .replace("{{BUTTON}}", html.escape(button[0], quote=False)).replace("{{LINES}}", json.dumps(button[1:]))


for path, args in PAGES.items():
    (site / path).mkdir()
    (site / path / "index.html").write_text(page(*args), encoding="utf-8")
home = page("site", "home", "Nothing to scan here.", "Yet you came all this way.", DONT_PRESS)
for name in ("index.html", "404.html"):
    (site / name).write_text(home, encoding="utf-8")
for f in (root / "assets").iterdir():
    shutil.copy(f, site)
(site / "CNAME").write_text(HOST.split("//")[1] + "\n")
(site / ".nojekyll").write_text("")

for path, name in CODES.items():
    url = f"{HOST}/{path}"
    q = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=40, border=4)
    q.add_data(url)
    q.make(fit=True)
    out = codes / f"{name}.png"
    q.make_image().save(out)
    read, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(out)))
    if read != url:
        raise SystemExit(f"{out.name}: reads as {read!r}, expected {url}")
    print(f"{out.name}: {q.modules_count}x{q.modules_count} modules, reads {read}")
print("pages:", ", ".join("/" + p for p in PAGES))
