"""Fetch, freeze, and SHA-256 hash 《窮通寶鑑》 chapters from Chinese Wikisource."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = STUDY_ROOT / "sources" / "qiongtong_baojian_wikisource"
API_URL = "https://zh.wikisource.org/w/api.php"
USER_AGENT = "pillarmind-study/1.0 (local classical research; non-commercial)"


def api_get(params: dict) -> dict:
    qs = urllib.parse.urlencode({"format": "json", "formatversion": "2", **params})
    req = urllib.request.Request(f"{API_URL}?{qs}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def discover_titles() -> list[str]:
    # Check root page links first, plus prefix search.
    found: list[str] = []
    seen: set[str] = set()

    def add(t: str) -> None:
        if t not in seen and "窮通寶鑑" in t:
            seen.add(t)
            found.append(t)

    add("窮通寶鑑")
    root = api_get({"action": "query", "prop": "links", "pllimit": "500", "titles": "窮通寶鑑"})
    for page in root.get("query", {}).get("pages", []):
        for link in page.get("links", []):
            title = link.get("title", "")
            if title.startswith("窮通寶鑑/") or title == "窮通寶鑑":
                add(title)

    ps = api_get({"action": "query", "list": "prefixsearch", "pslimit": "100", "pssearch": "窮通寶鑑/"})
    for hit in ps.get("query", {}).get("prefixsearch", []):
        add(hit.get("title", ""))

    # Also check simplified title fallback just in case.
    if len(found) <= 1:
        ps2 = api_get({"action": "query", "list": "prefixsearch", "pslimit": "100", "pssearch": "穷通宝鉴"})
        for hit in ps2.get("query", {}).get("prefixsearch", []):
            t = hit.get("title", "")
            if t not in seen:
                seen.add(t)
                found.append(t)

    return found


def safe_filename(title: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|]+', "_", title).strip("_")
    return cleaned + ".wiki.txt"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    titles = discover_titles()
    print(f"Discovered {len(titles)} title(s):")
    for t in titles:
        print("  -", t)

    manifest_entries = []
    accessed_at = dt.datetime.now(dt.timezone.utc).isoformat()
    for title in titles:
        res = api_get({
            "action": "query",
            "prop": "revisions",
            "rvprop": "ids|timestamp|content",
            "rvslots": "main",
            "titles": title,
        })
        pages = res.get("query", {}).get("pages", [])
        if not pages or pages[0].get("missing"):
            print(f"  [SKIP missing] {title}")
            continue
        page = pages[0]
        rev = (page.get("revisions") or [{}])[0]
        revid = rev.get("revid")
        rev_ts = rev.get("timestamp", "")
        content = ((rev.get("slots") or {}).get("main") or {}).get("content", "")
        raw_bytes = content.encode("utf-8")
        digest = sha256_bytes(raw_bytes)
        fname = safe_filename(title)
        (OUT_DIR / fname).write_bytes(raw_bytes)
        oldid_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
        manifest_entries.append({
            "title": title,
            "file": fname,
            "revid": revid,
            "rev_timestamp": rev_ts,
            "oldid_url": oldid_url,
            "accessed_at_utc": accessed_at,
            "bytes": len(raw_bytes),
            "sha256": digest,
        })
        print(f"  [SAVED] {title} -> {fname} (rev={revid}, {len(raw_bytes):,} bytes)")
        time.sleep(0.2)

    manifest = {
        "work": "窮通寶鑑",
        "source": "Chinese Wikisource (zh.wikisource.org)",
        "fetched_at_utc": accessed_at,
        "entries": manifest_entries,
    }
    (OUT_DIR / "witness_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Manifest written: {OUT_DIR / 'witness_manifest.json'} ({len(manifest_entries)} files)")


if __name__ == "__main__":
    main()
