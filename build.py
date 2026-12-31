"""Builds go.agmikor.com: one small page per link, each with its own Google Play tag, and the QR codes for the films.

    python build.py      -> docs/ (what GitHub Pages hosts) and codes/ (PNG for the films)

The code in a film is the same on every platform, so a film's link (/2) tells WHICH FILM worked,
and the links in the profiles (/t, /y, /i) tell WHICH PLATFORM.
"""
import shutil
from pathlib import Path
from urllib.parse import quote
import cv2
import qrcode
from qrcode.constants import ERROR_CORRECT_M

HOST = "https://go.agmikor.com"
APP = "com.agmikor.codescanner"

# path: (utm_source, utm_campaign, headline, line under it)
PAGES = {
    "2": ("video_code", "pilot2", "You did it anyway.", "We said don't screenshot it. One rule. One."),
    "t": ("tiktok", "bio", "You found the link.", "Nobody told you not to click this one."),
    "y": ("youtube", "bio", "You found the link.", "Nobody told you not to click this one."),
    "i": ("instagram", "bio", "You found the link.", "Nobody told you not to click this one."),
}
CODES = ["2"]

root = Path(__file__).parent
template = (root / "template.html").read_text(encoding="utf-8")
site, codes = root / "docs", root / "codes"
for d in (site, codes):
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(exist_ok=True)  # the folder itself survives while a local server runs in it


def page(source, campaign, title, line):
    ref = quote(f"utm_source={source}&utm_campaign={campaign}", safe="")
    url = f"https://play.google.com/store/apps/details?id={APP}&amp;referrer={ref}"
    return template.replace("{{PLAY}}", url).replace("{{TITLE}}", title).replace("{{LINE}}", line)


for path, args in PAGES.items():
    (site / path).mkdir()
    (site / path / "index.html").write_text(page(*args), encoding="utf-8")
home = page("site", "home", "Nothing to scan here.", "Yet you came all this way.")
for name in ("index.html", "404.html"):
    (site / name).write_text(home, encoding="utf-8")
(site / "CNAME").write_text(HOST.split("//")[1] + "\n")
(site / ".nojekyll").write_text("")

for path in CODES:
    url = f"{HOST}/{path}"
    q = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=40, border=4)
    q.add_data(url)
    q.make(fit=True)
    out = codes / f"pilot{path}.png"
    q.make_image().save(out)
    read, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(out)))
    if read != url:
        raise SystemExit(f"{out.name}: reads as {read!r}, expected {url}")
    print(f"{out.name}: {q.modules_count}x{q.modules_count} modules, reads {read}")
print("pages:", ", ".join("/" + p for p in PAGES))
