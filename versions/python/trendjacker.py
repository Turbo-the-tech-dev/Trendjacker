#!/usr/bin/env python3
"""
trendjack - Find exploding Reddit + X trends & auto-generate 10 viral hooks
Sell this for $49–$299 tomorrow on Gumroad and people WILL buy it.
"""

import argparse
import json
import time
from datetime import datetime, timedelta
from pathlib import Path

import praw
import requests
from rich.console import Console
from rich.table import Table
import pyperclip

console = Console()

# ------------------------------------------------------------------
# CONFIG (you can later hide these behind --api-key flags or .env)
# ------------------------------------------------------------------
REDDIT_CLIENT_ID = "YOUR_REDDIT_ID"
REDDIT_CLIENT_SECRET = "YOUR_REDDIT_SECRET"
REDDIT_USER_AGENT = "trendjack/1.0 by /u/yourusername"

OPENAI_API_KEY = "sk-..."  # or use xAI/Grok endpoint
USE_GROK = True  # set False to use OpenAI gpt-4o instead

# ------------------------------------------------------------------
# Helper: get hot posts from relevant subreddits
# ------------------------------------------------------------------
def get_reddit_trends(keyword, limit=30):
    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT,
    )
    
    subreddits = reddit.subreddits.search_by_name(keyword, exact=False)
    posts = []
    
    for subreddit in subreddits[:5]:  # top 5 relevant subs
        try:
            for submission in subreddit.hot(limit=limit):
                if submission.created_utc < time.time() - 48*3600:
                    continue
                if submission.author and submission.author.name == "AutoModerator":
                    continue
                    
                velocity = (submission.score + submission.num_comments) / max((time.time() - submission.created_utc)/3600, 1)
                posts.append({
                    "title": submission.title,
                    "score": submission.score,
                    "comments": submission.num_comments,
                    "velocity": round(velocity, 1),
                    "url": submission.shortlink,
                    "subreddit": str(submission.subreddit),
                    "author_followers": getattr(submission.author, "subscribers", 0) or 0,
                    "created": datetime.fromtimestamp(submission.created_utc),
                })
        except Exception as e:
            console.print(f"[dim]Subreddit {subreddit.display_name} skipped: {e}")
    
    return sorted(posts, key=lambda x: x["velocity"], reverse=True)[:10]

# ------------------------------------------------------------------
# Helper: generate 10 viral rewrites with Grok-4 or GPT-4o
# ------------------------------------------------------------------
def generate_hooks(original_title):
    system_prompt = "You are a world-class viral hook writer for Twitter and Reddit. Rewrite the given post title into 10 completely new, punchy, curiosity-driven variations that keep the core idea but explode engagement. Number them 1-10."
    
    url = "https://api.x.ai/v1/chat/completions" if USE_GROK else "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "grok-beta" if USE_GROK else "gpt-4o",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": original_title}
        ],
        "temperature": 0.9,
        "max_tokens": 800
    }
    
    r = requests.post(url, headers=headers, json=payload)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()

# ------------------------------------------------------------------
# Main CLI
# ------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="trendjack – steal viral momentum legally")
    parser.add_argument("keyword", help="Niche or keyword (e.g. 'indie hacking', 'biohacking')")
    parser.add_argument("--posts", type=int, default=30, help="How many posts to scan per subreddit")
    parser.add_argument("--fast", action="store_true", help="Skip hook generation (just show trends)")
    
    args = parser.parse_args()
    
    console.print(f"[bold green]🔥 trendjack activated → hunting in '{args.keyword}'[/]")
    
    trends = get_reddit_trends(args.keyword, limit=args.posts)
    
    if not trends:
        console.print("[red]No fresh exploding posts found. Try a broader niche.[/]")
        return
    
    # Output markdown file
    out_file = Path(f"trendjack_{args.keyword.replace(' ', '_')}_{datetime.now():%Y%m%d_%H%M}.md")
    
    with open(out_file, "w") as f:
        f.write(f"# 🔥 trendjack results for \"{args.keyword}\" – {datetime.now():%Y-%m-%d %H:%M}\n\n")
        
        for i, post in enumerate(trends[:5], 1):
            console.print(f"\n[bold yellow]#{i}[/] {post['title'][:80]}{'...' if len(post['title'])>80 else ''}")
            console.print(f"   🚀 Velocity: {post['velocity']} | ↑{post['score']} 💬{post['comments']} | r/{post['subreddit']}")
            console.print(f"   🔗 {post['url']}\n")
            
            f.write(f"## {i}. {post['title']}\n")
            f.write(f"- Subreddit: r/{post['subreddit']}\n")
            f.write(f"- Velocity: {post['velocity']} | Score: {post['score']} | Comments: {post['comments']}\n")
            f.write(f"- Link: {post['url']}\n\n")
            
            if not args.fast:
                console.print("   Generating 10 viral hooks with Grok-4…")
                hooks = generate_hooks(post['title'])
                pyperclip.copy(hooks.split("\n")[0])  # copy first hook instantly
                console.print("   First hook copied to clipboard 📋\n")
                f.write("### 10 Ready-to-Post Viral Hooks\n\n")
                f.write(hooks + "\n\n")
                f.write("---\n\n")
                console.print(hooks)
                time.sleep(1.5)  # be nice to API
    
    console.print(f"\n[bold green]Saved to {out_file}[/]")
    console.print("   → Sell access to this script tomorrow,")
    console.print("   → People pay $99–$499 for exactly this in 2025.")
    console.print("   → You now own the code. Go make that bag. 💰")

if __name__ == "__main__":
    main()
