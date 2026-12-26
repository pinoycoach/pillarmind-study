"""Search open public-domain witnesses (ctext.org, Chinese Wikisource) for 乙_丑 (十二月乙木 / 臘月乙木)."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import pathlib
import re
import urllib.parse
import urllib.request

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = STUDY_ROOT / "sources" / "qiongtong_baojian_supplement"
UA = {"User-Agent": "pillarmind-study/1.0 (local classical research; non-commercial)"}


def get_text(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def is_gated(html: str) -> bool:
    return bool(re.search(r"captcha|verify you are human|cloudflare|turnstile|recaptcha", html, re.I))


def check_wikisource() -> None:
    for term in ("十二月乙木", "腊月乙木", "臘月乙木", "造化元鑰", "栏江网"):
        url = (
            "https://zh.wikisource.org/w/api.php?action=query&format=json&list=search&srsearch="
            + urllib.parse.quote(term)
        )
        data = json.loads(get_text(url))
        hits = [(h["title"], h["pageid"]) for h in data.get("query", {}).get("search", [])[:5]]
        print(f"WS[{term}]:", hits)


def check_ctext() -> str | None:
    search_url = "https://ctext.org/searchbooks.pl?if=gb&searchu=" + urllib.parse.quote("窮通寶鑑")
    html = get_text(search_url)
    if is_gated(html):
        print("CTEXT: gated/anti-bot page detected — stopping on ctext immediately.")
        return None
    links = sorted(set(re.findall(r'href="([^"]*(?:wiki\.pl\?if=gb&(?:res|chapter)=|qiong|lanjiang)[^"]*)"', html, re.I)))
    print(f"CTEXT search len={len(html)}, links={links[:15]}")
    # Also try direct wiki search for 十二月乙木.
    ws_url = "https://ctext.org/wiki.pl?if=gb&remap=gb"
    for term in ("十二月乙木", "窮通寶鑑", "欄江網"):
        q = "https://ctext.org/searchbooks.pl?if=gb&searchu=" + urllib.parse.quote(term)
        h = get_text(q)
        if is_gated(h):
            print(f"CTEXT[{term}]: gated — stopping.")
            return None
        matches = re.findall(r'href="(wiki\.pl\?[^"]+)"[^>]*>([^<]{1,40})', h)
        if matches:
            print(f"CTEXT[{term}] wiki matches:", matches[:10])
            for href, label in matches[:3]:
                if "乙" in label or "窮通" in label or "穷通" in label or "欄江" in label:
                    return "https://ctext.org/" + href.replace("&amp;", "&")
    return None


def main() -> None:
    check_wikisource()
    found = check_ctext()
    if found:
        print("Candidate ctext URL:", found)
        page_html = get_text(found)
        if is_gated(page_html):
            print("CTEXT candidate page gated — stopping.")
            return
        print(f"Fetched ctext candidate ({len(page_html):,} chars); searching for 十二月乙木 / 腊月乙木...")
        for pat in (r"十二月乙木.{0,600}", r"臘月乙木.{0,600}", r"腊月乙木.{0,600}"):
            m = re.search(pat, re.sub(r"<[^>]+>", "", page_html), re.S)
            if m:
                snippet = re.sub(r"\s+", " ", m.group(0)).strip()
                OUT_DIR.mkdir(parents=True, exist_ok=True)
                raw = snippet.encode("utf-8")
                (OUT_DIR / "yi_chou_ctext_raw.txt").write_bytes(raw)
                manifest = {
                    "slot": "乙_丑",
                    "source": "ctext.org",
                    "url": found,
                    "accessed_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                }
                (OUT_DIR / "witness_manifest.json").write_text(
                    json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
                print("FOUND & SAVED 乙_丑:", snippet[:250])
                return
        print("Not found inside candidate ctext page.")


if __name__ == "__main__":
    main()
