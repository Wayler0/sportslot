"""Post picks to your Telegram channel as an image with a caption.

    python3 generator/telegram_post.py              auto: today's most confident tips
    python3 generator/telegram_post.py 2 3 7        your own picks (numbers from generator/post.py)
    python3 generator/telegram_post.py --dry-run    build image + caption, don't send
    python3 generator/telegram_post.py --find-chat  show the chats your bot can see (to get a chat id)

Needs TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID, from the environment or .env.
"""
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from html import escape, unescape
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
import post  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.telegram.org/bot{token}/{method}"


def load_dotenv():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def call(token, method, fields=None, files=None):
    """Telegram Bot API call; multipart when files are given. Returns the 'result' field."""
    url = API.format(token=token, method=method)
    if files:
        boundary = uuid.uuid4().hex
        body = io.BytesIO()
        for k, v in (fields or {}).items():
            body.write(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, (fname, data, ctype) in files.items():
            body.write(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{fname}"\r\n'
                       f"Content-Type: {ctype}\r\n\r\n".encode())
            body.write(data + b"\r\n")
        body.write(f"--{boundary}--\r\n".encode())
        req = urllib.request.Request(url, data=body.getvalue(),
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        req = urllib.request.Request(url, data=json.dumps(fields or {}).encode(),
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["result"]
    except urllib.error.HTTPError as err:
        detail = json.loads(err.read() or b"{}").get("description", "")
        sys.exit(f"Telegram {method} failed ({err.code}): {detail}")


def auto_picks(rows, tz, limit):
    """The most confident tips on the next day that still has matches to come."""
    if not rows:
        return []
    first_day = post.local(rows[0], tz).date()
    day = [p for p in rows if post.local(p, tz).date() == first_day]
    best = sorted(day, key=lambda p: p["tip"]["prob"], reverse=True)[:limit]
    return sorted(best, key=lambda p: p["utc"])


def caption(picks, cfg, tz):
    url = cfg["base_url"].rstrip("/")
    days = sorted({post.local(p, tz).date() for p in picks})
    head = "TODAY'S PICKS" if days == [datetime.now(tz).date()] else "TOP PICKS"
    lines = [f"⚽ <b>{head}</b> · {days[0]:%a %d %b}", ""]
    for p in picks:
        t = post.local(p, tz)
        lines.append(f"🕒 {t:%H:%M} · <b>{escape(post.name(p, 'home'))} vs {escape(post.name(p, 'away'))}</b>")
        lines.append(f"   👉 {escape(p['tip']['label'])} ({round(p['tip']['prob'] * 100)}%)"
                     f" · <a href=\"{url}/predictions/{p['slug']}/\">analysis</a>")
    lines += ["", f"📊 Every result, win or loss: <a href=\"{url}/results/\">our record</a>",
              "🔞 18+ · Model estimates, never guaranteed · Bet responsibly"]
    footer = lines[-3:]
    body = lines[:-3]
    while visible_len("\n".join(body + footer)) > 1024 and len(body) > 4:
        body = body[:-2]  # drop the last pick (2 lines); the image still shows every pick
    return "\n".join(body + footer)


def visible_len(html_text):
    """Telegram's caption limit counts the text after HTML tags are parsed out."""
    return len(unescape(re.sub(r"<[^>]+>", "", html_text)))


def main(argv):
    load_dotenv()
    cfg = json.loads((ROOT / "config.json").read_text())
    tz = ZoneInfo(cfg["timezone"])
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    dry = "--dry-run" in argv

    if "--find-chat" in argv:
        if not token:
            sys.exit("Set TELEGRAM_BOT_TOKEN first.")
        me = call(token, "getMe")
        print(f"Bot: @{me['username']}\nChats seen recently (post something in your channel first):")
        seen = {}
        for u in call(token, "getUpdates"):
            msg = u.get("channel_post") or u.get("message") or u.get("my_chat_member") or {}
            c = msg.get("chat")
            if c:
                seen[c["id"]] = f"{c.get('title') or c.get('username') or c.get('first_name')} ({c['type']})"
        for cid, label in seen.items():
            print(f"  TELEGRAM_CHAT_ID={cid}   {label}")
        if not seen:
            print("  none yet: add the bot to your channel as admin, post a message there, then run again.")
        return

    rows = post.upcoming(tz)
    nums = [a for a in argv if not a.startswith("--")]
    if nums:
        try:
            picks = [rows[int(n) - 1] for n in dict.fromkeys(nums)]
        except (ValueError, IndexError):
            sys.exit("Unknown pick number. Run python3 generator/post.py to see the list.")
        picks.sort(key=lambda p: p["utc"])
    else:
        picks = auto_picks(rows, tz, cfg.get("telegram", {}).get("auto_picks", 5))
    if not picks:
        print("No upcoming tips to post.")
        return
    if len(picks) > post.MAX_PICKS:
        sys.exit(f"Pick at most {post.MAX_PICKS} matches.")

    img = post.render(picks, cfg, tz)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    text = caption(picks, cfg, tz)

    if dry:
        out = ROOT / "posts"
        out.mkdir(exist_ok=True)
        path = out / "telegram-preview.png"
        path.write_bytes(buf.getvalue())
        print(f"DRY RUN, nothing sent. Image: {path}\n\n{text}")
        return
    if not token or not chat:
        sys.exit("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID (in .env locally, or as GitHub secrets).")
    msg = call(token, "sendPhoto", {"chat_id": chat, "caption": text, "parse_mode": "HTML"},
               {"photo": ("picks.png", buf.getvalue(), "image/png")})
    print(f"Posted {len(picks)} picks to {msg['chat'].get('title') or chat} (message {msg['message_id']}).")


if __name__ == "__main__":
    main(sys.argv[1:])
