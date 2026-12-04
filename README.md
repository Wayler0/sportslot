# SportSlot: football predictions site (Kenya)

A static site that updates itself every day. A GitHub Action pulls fixtures and league tables,
runs a Poisson model, publishes a page per match, grades past tips, and commits the result.
Render serves the `dist/` folder for free.

## Layout

| Path | What it is |
|---|---|
| `config.json` | Site name, domain, **affiliate links**, VIP prices, M-Pesa till, Telegram links |
| `generator/build.py` | Entry point: fetch → predict → grade → write `dist/` |
| `generator/model.py` | Poisson model, tip selection, grading |
| `generator/data.py` | football-data.org client and demo data |
| `generator/pages.py` | All HTML/CSS |
| `data/predictions.json` | Full history of tips and results (the public record) |
| `.github/workflows/daily.yml` | Runs 07:00 and 00:00 EAT |
| `render.yaml` | Render static site config |

## Run locally

```sh
python3 generator/build.py --demo                       # sample data, no key needed
FOOTBALL_DATA_API_KEY=xxx python3 generator/build.py    # real fixtures
python3 -m http.server -d dist 8000                     # open http://localhost:8000
```

## Go live

1. **API key**: register free at https://www.football-data.org/client/register.
2. **Domain**: buy one (Namecheap, Cloudflare, or a .co.ke registrar). Put it in `config.json` → `base_url`.
3. **Edit `config.json`**: site name, affiliate links, M-Pesa till, Telegram/WhatsApp.
4. **GitHub**: create a repo, push this folder, then go to Settings → Secrets → Actions and add
   `FOOTBALL_DATA_API_KEY`. Run the "Daily predictions" workflow once by hand from the Actions tab.
5. **Render**: New → Blueprint, pick the repo (it reads `render.yaml`). Then add your domain under the
   service's Custom Domains and set the DNS records Render shows you.
6. **Google**: add the site in Google Search Console and submit `https://yourdomain/sitemap.xml`.

## Affiliate programs to apply to

Betika, SportPesa, Odibets, Mozzartbet, 22Bet and 1xBet all run affiliate programs. Apply once the
site is live with a few weeks of results. Use only BCLB-licensed operators for Kenyan traffic.

## Rules the site follows (keep it this way)

- 18+ notice and responsible gambling page on every page.
- No "guaranteed", "sure" or "fixed" claims. Losing tips stay on the results page.
- Affiliate links are marked `rel="sponsored"` and disclosed.

## Social media images of your picks

```sh
python3 generator/post.py              # numbered list of upcoming tips
python3 generator/post.py 2 3 7        # feed post, 1080x1350 (Instagram, Facebook, X)
python3 generator/post.py 2 3 7 --story  # 1080x1920 (WhatsApp status, Instagram/TikTok story)
python3 generator/post.py all          # every upcoming tip, max 8
```

Images land in `posts/` (not committed). Run `git pull` first so you pick from the latest tips.

## Telegram bot

Every day at 07:00 EAT the workflow posts an image of the day's 5 most confident tips (set
`telegram.auto_picks` in `config.json`) to your channel, with a caption linking each match's analysis.

Setup (once):
1. In Telegram, message **@BotFather** → `/newbot` → copy the bot token.
2. Create your channel, then add the bot as an **admin** with permission to post.
3. Chat id: `@yourchannel` for a public channel. For a private one, post any message in the channel
   and run `python3 generator/telegram_post.py --find-chat`.
4. Add GitHub secrets `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. For local use, add the same two
   lines to `.env`.

Manual posting:
```sh
python3 generator/telegram_post.py --dry-run   # preview image + caption, sends nothing
python3 generator/telegram_post.py             # post today's top picks now
python3 generator/telegram_post.py 2 3 7       # post your own picks (numbers from post.py)
```
To post from GitHub instead: Actions → Daily predictions → Run workflow → tick "Post today's top picks".
