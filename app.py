from flask import Flask, jsonify, send_from_directory
import requests, re, random
from bs4 import BeautifulSoup

app = Flask(__name__, static_url_path="", static_folder="static")

BASE = "https://over-the-garden-wall.fandom.com"
API  = f"{BASE}/api.php"
PAGE = "Transcript"

HEADERS = {"User-Agent": "Mozilla/5.0 (WWGD scraper for personal project)"}

def get_chapter_sections():
    """Return a list of section indices whose titles start with 'Chapter '."""
    r = requests.get(API, params={
        "action": "parse",
        "page": PAGE,
        "prop": "sections",
        "format": "json"
    }, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    out = []
    for s in data.get("parse", {}).get("sections", []):
        if s.get("line", "").startswith("Chapter "):
            out.append(int(s["index"]))
    return out

def fetch_section_html(section_index: int) -> str:
    r = requests.get(API, params={
        "action": "parse",
        "page": PAGE,
        "prop": "text",
        "section": section_index,
        "format": "json"
    }, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    return data["parse"]["text"]["*"]  # HTML string

def extract_greg_lines_from_html(html: str) -> list[str]:
    """Return lines spoken by Greg from a section's HTML."""
    soup = BeautifulSoup(html, "html.parser")
    lines = []
    blocks = [p.get_text(" ", strip=True) for p in soup.select("p")]
    blocks += [li.get_text(" ", strip=True) for li in soup.select("ul > li, ol > li")]
    for t in blocks:
        if re.match(r"^\s*Greg(?:\s*\([^)]*\))?\s*:", t):
            t = " ".join(t.split())
            lines.append(t)
    return lines

def load_all_greg_lines() -> list[str]:
    """Fetch all chapters and aggregate unique Greg lines."""
    indices = get_chapter_sections()
    all_lines = []
    for idx in indices:
        html = fetch_section_html(idx)
        all_lines.extend(extract_greg_lines_from_html(html))
    seen = set()
    uniq = []
    for t in all_lines:
        k = t.lower()
        if k not in seen:
            seen.add(k)
            uniq.append(t)
    return uniq

try:
    GREG_LINES = load_all_greg_lines()
except Exception as e:
    print("Error loading Greg lines (startup):", repr(e))
    GREG_LINES = ["Greg: Potatoes and Molasses!"]

@app.get("/api/random")
def api_random():
    if not GREG_LINES:
        return jsonify({"error": "No lines found"}), 500
    return jsonify({"line": random.choice(GREG_LINES)})


@app.get("/")
def index():
    return send_from_directory("static", "index.html")

if __name__ == "__main__":
    app.run(debug=True)
