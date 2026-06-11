#!/usr/bin/env python3
"""
Reddit sentiment scraper for the smart-glasses passive-sensing problem space.

Reddit's .json endpoints 403 even a stealth browser, but old.reddit.com renders
fine. We use Scrapling's StealthyFetcher (fingerprint-spoofed headless Chromium)
to load public old.reddit search-result pages and parse them with CSS selectors.
Read-only, polite throttle, stored locally for research synthesis.

Output: scrape/data/<subreddit>__<query-slug>.json
        scrape/data/_corpus.jsonl   (flattened, one result per line)
"""
import json
import re
import time
from pathlib import Path
from urllib.parse import quote_plus

from scrapling.fetchers import StealthyFetcher

OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

# (subreddit, query). Aimed at REAL sentiment about the problem space.
TARGETS = [
    ("smartglasses", "passive recording memory"),
    ("smartglasses", "battery all day wear"),
    ("smartglasses", "ai assistant useful"),
    ("smartglasses", "privacy recording people"),
    ("RayBanStories", "recording privacy"),
    ("MetaRayBan", "ai memory"),
    ("augmentedreality", "always on capture"),
    ("QuantifiedSelf", "stress context"),
    ("QuantifiedSelf", "passive sensing"),
    ("QuantifiedSelf", "journaling automatic"),
    ("Biohackers", "HRV stress"),
    ("Whoop", "journal context"),
    ("ouraring", "stress mood tags"),
    ("therapists", "wearable session"),
    ("ADHD", "passive reminder context"),
    ("Anxiety", "track triggers"),
    ("lifelogging", "wearable camera"),
    ("lifelogging", "automatic capture"),
]


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]


def search_url(sub: str, q: str, sort: str = "top", t: str = "all") -> str:
    return (
        f"https://old.reddit.com/r/{sub}/search"
        f"?q={quote_plus(q)}&restrict_sr=on&sort={sort}&t={t}"
    )


def num(s):
    if not s:
        return None
    m = re.search(r"-?\d[\d,]*", s)
    return int(m.group(0).replace(",", "")) if m else None


def first(sel, css):
    got = sel.css(css)
    return got[0] if len(got) else None


def parse(page, sub, q):
    results = []
    for r in page.css("div.search-result-link"):
        title_a = first(r, "a.search-title")
        title = title_a.text.strip() if title_a else None
        href = title_a.attrib.get("href") if title_a else None
        score_el = first(r, "span.search-score")
        score = num(score_el.text) if score_el else None
        comments_el = first(r, "a.search-comments")
        comments = num(comments_el.text) if comments_el else None
        body_el = first(r, "div.search-result-body")
        body = body_el.text.strip()[:2000] if body_el else ""
        sr_el = first(r, "a.search-subreddit-link")
        subreddit = sr_el.text.strip() if sr_el else f"r/{sub}"
        if not title:
            continue
        results.append({
            "subreddit": subreddit,
            "query": q,
            "title": title,
            "body": body,
            "score": score,
            "comments": comments,
            "permalink": href,
        })
    return results


def main():
    corpus = (OUT / "_corpus.jsonl").open("w")
    total = 0
    for sub, q in TARGETS:
        url = search_url(sub, q)
        print(f"[fetch] r/{sub:18s} q={q!r}", flush=True)
        try:
            page = StealthyFetcher.fetch(url, headless=True, network_idle=True, timeout=45000)
            status = getattr(page, "status", "?")
        except Exception as e:
            print(f"   !! {type(e).__name__}: {e}", flush=True)
            time.sleep(4)
            continue
        rows = parse(page, sub, q)
        (OUT / f"{slug(sub)}__{slug(q)}.json").write_text(
            json.dumps({"subreddit": sub, "query": q, "results": rows}, indent=2)
        )
        for row in rows:
            corpus.write(json.dumps(row) + "\n")
        total += len(rows)
        print(f"   -> {len(rows):2d} results  (status {status})", flush=True)
        time.sleep(2)
    corpus.close()
    print(f"\nDONE. {total} results across {len(TARGETS)} queries -> {OUT/'_corpus.jsonl'}")


if __name__ == "__main__":
    main()
