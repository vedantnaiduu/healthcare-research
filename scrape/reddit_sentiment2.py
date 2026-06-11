#!/usr/bin/env python3
"""
Scrapling sweep #2 — niche-specific sentiment for the pivot research:
voice-first journaling, ADHD tooling, AI pendants, alternative glasses,
therapist documentation burden, field/clinical wearable capture.

Same old.reddit.com search HTML approach as reddit_sentiment.py.
Output: scrape/data2/
"""
import json
import re
import time
from pathlib import Path
from urllib.parse import quote_plus

from scrapling.fetchers import StealthyFetcher

OUT = Path(__file__).parent / "data2"
OUT.mkdir(exist_ok=True)

TARGETS = [
    # --- alternative glasses communities ---
    ("EvenRealities", "G2 SDK app"),
    ("EvenRealities", "battery daily use"),
    ("smartglasses", "Rokid Halliday Even comparison"),
    ("smartglasses", "open SDK developer"),
    # --- AI pendants / always-on recorders: lived experience ---
    ("omi_ai", "memory transcript"),
    ("LimitlessAI", "pendant daily"),
    ("wearables", "AI pendant recorder"),
    ("PlaudNote", "transcription daily"),
    # --- ADHD voice-first behavior ---
    ("ADHD", "voice memos brain dump"),
    ("ADHD", "forgot what I was thinking"),
    ("ADHD_Programmers", "voice notes capture"),
    ("adhdwomen", "voice notes remember"),
    # --- journaling / voice journaling demand ---
    ("Journaling", "voice journal app"),
    ("DecidingToBeBetter", "track mood triggers"),
    # --- therapy-side documentation + between-session ---
    ("therapists", "documentation burden notes"),
    ("therapists", "between sessions client tracking"),
    ("TalkTherapy", "remember what to bring up"),
    # --- B2B / clinical field capture ---
    ("nursing", "smart glasses documentation"),
    ("Paramedics", "body camera documentation"),
    ("InspectionsPro", "photo documentation app"),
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
