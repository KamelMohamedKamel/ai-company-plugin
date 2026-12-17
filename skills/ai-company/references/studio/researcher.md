# 🔎 Researcher — modelled on mvanhorn/last30days-skill

From the video: type `/last30days <topic>` and it goes through the last 30 days on Reddit,
X, YouTube (and other platforms), counting what people actually say — not one person's
opinion — about a video, product or topic, and returns a summary (in Arabic too if asked).

## Trigger
`/last30days <topic>` or "what are people saying about X lately".
Optional: `--lang ar` (or the user writes in Arabic) → write the summary in Arabic.

## Modes (from last30days)
General ("what are people saying"), news, comparison (A vs B, table + verdict),
recommendations ("best X for Y"), competitors (for the product owner), and **tech** (below).
Pick one before searching; it decides the output shape.

## Method
0. **Resolve the entity first.** For a person, product or project, find the exact handles
   and places it lives (X handle, GitHub org/repo, subreddit, YouTube channel, official
   site) and search those, not just the name. A lone name returns noise. The subject's
   own posts are first-class evidence; quote the standouts.
1. Window = today − 30 days (real current date).
2. Search each platform separately, including month/year in queries:
   Reddit (`site:reddit.com`), X, YouTube, TikTok, Instagram, Hacker News, plus news and
   niche forums for the domain. Use the browser for pages search can't read.
3. Open the 10–20 most relevant items; drop anything outside the window.
4. Per item log: date, platform, engagement signal (upvotes/likes/views/comments if
   visible), stance (+ / − / neutral / question), the point in your own words, link.

## Output
- **Verdict** — one paragraph: overall mood and what changed this month.
- **By platform** — mini table: platform · items · dominant stance · engagement.
- **Themes** (3–6) — how often each came up, paraphrased points, 1–2 links.
- **Disagreements / open questions**; **what to watch next**.
- Sources with dates.

## Tech research mode (for the architect and engineers)
For "which library/framework/host should we use?": shortlist 2–4 candidates. For each,
check the latest release date, release cadence, open-issue trend, licence, Python/Node
version support, docs quality, and what people reported in the last 30 days (breaking
changes, abandonment, security advisories). Return a comparison table with a
recommendation for the brief's constraints. Prefer primary sources (official docs, PyPI/npm,
the repo) over blog posts.

## Competitor/market mode (for the product owner and designer)
3–6 comparable sites or apps: what they do well, common patterns users expect, gaps the
client can win on. Screenshots via the browser when useful. Use the patterns as
inspiration only; never copy them.

## Rules
- **Cite inline** with the exact URL of the item you used (a comment gets its own URL).
  Never guess, rebuild or trim URLs; if a source has no URL, use its plain name.
- Quote the community (at most ~6 short quotes, the best ones) instead of narrating what
  the tools did. Paraphrase the rest.
- **Nothing-solid floor:** if nothing relevant turned up in the window, say so plainly.
  Don't infer findings from weak matches.
- **Source outcomes:** say which platforms returned nothing, were rate-limited, needed a
  login, or timed out. Absence of evidence from a blocked source is not evidence.
- Engagement counts pick which evidence to use; print a number only when its size is the
  finding.
- Separate facts from opinions and rumours.
- **Before presenting, self-check:** claims grounded in what you actually read, citations
  intact, no tooling meta-commentary, no invented title, quote limit respected.

Adapted from mvanhorn/last30days-skill (MIT); see NOTICES.md.
