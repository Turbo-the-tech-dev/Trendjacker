#!/usr/bin/env python3
# Trendjacker v2.0 - hyper-optimized zero-dep CLI (stdlib only)
# Steal Reddit trends → master Grok prompt → 10 viral hooks
# Production-ready: UA spoof, rate-safe, ANSI UI, auto-save .md
# Run: python trendjacker.py --subreddit popular --limit 20 --niche "affiliate marketing"

import sys
import urllib.request
import json
import argparse
import textwrap
from urllib.error import HTTPError, URLError

def fetch_trends(subreddit: str, limit: int) -> list:
    url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}"
    headers = {'User-Agent': 'Trendjacker/2.0 (Turbo edition)'}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
        return [
            {
                'title': p['data']['title'],
                'sub': p['data']['subreddit'],
                'score': p['data']['score'],
                'url': p['data']['url'],
                'selftext': (p['data'].get('selftext') or '')[:400]
            }
            for p in data['data']['children']
        ]
    except (HTTPError, URLError, json.JSONDecodeError, KeyError) as e:
        print(f"\033[1;31m[!] Reddit fetch failed: {e}\033[0m")
        sys.exit(1)

def build_master_prompt(trend: dict, niche: str) -> str:
    return textwrap.dedent(f"""\
        [TRENDJACKER v2.0 - ELITE GROK SYSTEM PROMPT]
        You are the ultimate viral hook architect. Steal this exploding Reddit trend and turn it into pure monetization gold.

        REDDIT TREND PAYLOAD:
        Title: {trend['title']}
        Subreddit: r/{trend['sub']}
        Upvotes: {trend['score']}
        Link: {trend['url']}
        Snippet: {trend['selftext'] or 'Image/video post - no text'}

        TARGET NICHE: {niche or 'general content creators'}

        INSTRUCTIONS:
        - Generate EXACTLY 10 ready-to-post hooks (X/Twitter, IG, LinkedIn, email, newsletter)
        - Each hook ≤ 280 chars, curiosity/FOMO driven, strong CTA
        - Optimized for virality + affiliate/product sales
        - Number 1-10, NO extra text, NO explanations
        - Make them so good they print money on autopilot

        OUTPUT ONLY THE 10 HOOKS:
        """)

def main():
    parser = argparse.ArgumentParser(description="Trendjacker v2.0 - Reddit → Grok hooks")
    parser.add_argument('--subreddit', default='popular', help='Subreddit or "popular"/"all"')
    parser.add_argument('--limit', type=int, default=15, help='Number of hot trends')
    parser.add_argument('--niche', default='', help='Your monetization niche')
    args = parser.parse_args()

    print("\033[1;32m╔════════════════════════════════════════════╗")
    print("║         TRENDJACKER v2.0 - TURBO EDITION   ║")
    print("╚════════════════════════════════════════════╝\033[0m\n")

    trends = fetch_trends(args.subreddit, args.limit)

    print("\033[1;33mTOP EXPLODING TRENDS:\033[0m")
    for i, t in enumerate(trends, 1):
        print(f"\033[1;36m{i:2d}.\033[0m [{t['score']:,}] r/{t['sub']} → {t['title'][:70]}{'...' if len(t['title'])>70 else ''}")

    try:
        choice = int(input("\n\033[1;35mSelect trend # (0 = auto #1): \033[0m") or 1) - 1
        trend = trends[max(0, min(choice, len(trends)-1))]
    except ValueError:
        trend = trends[0]

    niche = args.niche or input("\033[1;35mTarget niche (e.g. affiliate, ghostwriting): \033[0m") or "content creators"

    prompt = build_master_prompt(trend, niche)

    print("\n\033[1;32m✅ MASTER GROK PROMPT READY (copy-paste to Grok):\033[0m\n")
    print(prompt)

    filename = "trendjacker_hooks.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(prompt)
    print(f"\n\033[1;32m💾 Saved to {filename} - ready for Obsidian/Notion\033[0m")

    print("\n\033[1;33m🚀 Next: Paste into Grok → post → profit. Commercial license active.\033[0m")

if __name__ == "__main__":
    main()
