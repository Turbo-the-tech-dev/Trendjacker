#!/usr/bin/env bash
# =============================================================================
# 🔥 trendjacker.sh
# Steal exploding Reddit trends → Get perfect Grok prompts → Make money
# Zero API keys • Pure curl + jq • Works on Mac/Linux
# Version 1.0 • March 2026
# =============================================================================

set -euo pipefail

# Colors for that premium CLI feel
RED='\033[1;31m'
GREEN='\033[1;32m'
YELLOW='\033[1;33m'
BLUE='\033[1;34m'
NC='\033[0m'

echo -e "\( {GREEN}🔥 Trendjacker.sh activated \){NC} — hunting viral momentum legally"

# Check dependencies
if ! command -v curl >/dev/null; then
    echo -e "\( {RED}Error: curl is required \){NC}"
    exit 1
fi
if ! command -v jq >/dev/null; then
    echo -e "\( {RED}Error: jq is required (brew install jq or apt install jq) \){NC}"
    exit 1
fi

# Get keyword
if [ $# -eq 0 ]; then
    echo -e "\( {YELLOW}Usage: \){NC} ./trendjacker.sh \"your niche\""
    echo -e "Example: ./trendjacker.sh \"indie hacking\""
    exit 1
fi

KEYWORD="$1"
SAFE_KEYWORD=$(echo "$KEYWORD" | tr ' ' '_')
TIMESTAMP=$(date +%Y%m%d_%H%M)
REPORT="trendjacker_\( {SAFE_KEYWORD}_ \){TIMESTAMP}.md"

echo -e "\( {BLUE}Searching Reddit for exploding posts in \" \){KEYWORD}\" (last 24h)...${NC}"

# Fetch real Reddit data (public JSON endpoint)
URL="https://www.reddit.com/search.json?q=$(echo "$KEYWORD" | sed 's/ /+/g')&sort=hot&t=day&limit=50"
DATA=$(curl -s -H "User-Agent: Trendjacker/1.0 (personal tool)" "$URL")

# Parse, calculate velocity, rank top 8 (jq magic)
RESULTS=$(echo "$DATA" | jq -r '
  .data.children[] |
  select(.data.score > 15 and .data.num_comments > 5) |
  {
    title: .data.title,
    score: .data.score,
    comments: .data.num_comments,
    age_hours: ((now - .data.created_utc)/3600 | floor),
    subreddit: .data.subreddit,
    url: "https://reddit.com" + .data.permalink
  } |
  .velocity = (.score + .comments) / (if .age_hours == 0 then 1 else .age_hours end) |
  "\(.velocity|floor)|\(.title)|\(.score)|\(.comments)|\(.age_hours)|\(.subreddit)|\(.url)"
' | sort -t'|' -k1 -nr | head -n 8)

if [ -z "$RESULTS" ]; then
    echo -e "\( {RED}No exploding posts right now. Try a hotter niche or wait a few hours. \){NC}"
    exit 1
fi

echo -e "\n\( {GREEN}✅ Found exploding trends! Ranked by velocity: \){NC}\n"

# Print beautiful table
echo -e "┌──────┬──────────────────────────────────────────────────────────────┬──────────┬───────┐"
echo -e "│ Rank │ Title                                                        │ Velocity │ r/    │"
echo -e "├──────┼──────────────────────────────────────────────────────────────┼──────────┼───────┤"

i=1
declare -a TITLES
while IFS='|' read -r velocity title score comments age subreddit url; do
    short_title=$(echo "$title" | cut -c1-58)
    [ \( {#title} -gt 58 ] && short_title=" \){short_title}..."
    printf "│ %4s │ %-60s │ %8s │ %-5s │\n" "#$i" "$short_title" "$velocity" "$subreddit"
    TITLES+=("$title|$url|$subreddit")
    ((i++))
done <<< "$RESULTS"

echo -e "└──────┴──────────────────────────────────────────────────────────────┴──────────┴───────┘"

# Generate full markdown report
cat > "$REPORT" << EOF
# 🔥 Trendjacker Report — ${KEYWORD}
**Generated:** $(date)
**Niche:** ${KEYWORD}

## Top Exploding Posts (by velocity)

EOF

i=1
while IFS='|' read -r velocity title score comments age subreddit url; do
    echo "## $i. $title" >> "$REPORT"
    echo "- Subreddit: r/$subreddit" >> "$REPORT"
    echo "- Velocity: $velocity | ↑$score | 💬$comments | Age: ${age}h" >> "$REPORT"
    echo "- Link: $url" >> "$REPORT"
    echo "" >> "$REPORT"
    echo "### 10 Viral Hooks (paste into Grok)" >> "$REPORT"
    echo '```' >> "$REPORT"
    echo "You are the world’s best viral hook writer. Rewrite the title below into exactly 10 punchy, curiosity-driven hooks for X/Reddit. Number them 1-10." >> "$REPORT"
    echo "" >> "$REPORT"
    echo "Original: $title" >> "$REPORT"
    echo '```' >> "$REPORT"
    echo "" >> "$REPORT"
    ((i++))
done <<< "$RESULTS"

echo -e "\n\( {GREEN}📁 Report saved: \){NC} $REPORT"
echo -e "\( {YELLOW}Pro move: \){NC} Open the file and copy any Grok prompt → paste at grok.x.ai"

# Auto-copy first Grok prompt to clipboard (Mac/Linux)
FIRST_TITLE=\( (echo " \){TITLES[0]}" | cut -d'|' -f1)
FIRST_PROMPT="You are the world’s best viral hook writer for X and Reddit.

Rewrite the original Reddit title below into exactly 10 completely new, punchy, high-engagement hooks.

Rules:
- Use curiosity, numbers, bold claims, questions
- Keep the core idea but make each 10x more clickable
- Number them 1-10
- Add one emoji when it fits

Original title: \"$FIRST_TITLE\""

if command -v pbcopy >/dev/null; then
    echo "$FIRST_PROMPT" | pbcopy
    echo -e "\( {GREEN}📋 First Grok prompt copied to clipboard! \){NC}"
elif command -v xclip >/dev/null; then
    echo "$FIRST_PROMPT" | xclip -selection clipboard
    echo -e "\( {GREEN}📋 First Grok prompt copied to clipboard! \){NC}"
fi

echo -e "\n\( {BLUE}🚀 Next steps to make money today: \){NC}"
echo "1. Open $REPORT"
echo "2. Paste any prompt into grok.x.ai → get 10 hooks in 8 seconds"
echo "3. Post 3 hooks on X/Reddit"
echo "4. Watch engagement + affiliate sales roll in"

echo -e "\n\( {GREEN}You now own a complete money-printing system: \){NC}"
echo "   • trendjack.py (previous)"
echo "   • Trendjacker.html"
echo "   • trendjacker.md"
echo "   • trendjacker.sh ← you’re here"

echo -e "\n${YELLOW}Sell this exact .sh file on Gumroad for \$49–\$99${NC}"
echo "People are paying for “no-install Reddit trend tools” like crazy in 2026."

echo -e "\n\( {GREEN}Go make that bag. 💰 \){NC}"
echo -e "Run again: ./trendjacker.sh \"new niche\""

# Make it executable reminder
chmod +x "$0" 2>/dev/null || true
