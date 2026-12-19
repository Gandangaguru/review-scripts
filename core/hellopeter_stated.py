"""HelloPeter's own statement of how a business replies (Kev, 2026-12-19).

Since HelloPeter's October 2026 rebuild, its pages no longer show which reviews got a private reply, so a count of
visible replies undercounts brands that answer privately. Each business page still states, for the last 12 months:
  negativeResponseRate  share of negative reviews the business answered (0-100), public and private
  negativeReplyTime     typical time to that reply, e.g. "5 hours 35 min" or null
  status                "verified" / "claimed" / "unclaimed"
The weekly crawl reads these once per brand and keeps the latest in platform_stated_replies, which the Sector Report
shows beside the replies we can see. Pure parsing here; one small write in save_stated().
"""
import json
import re
from datetime import datetime, timezone

_PUSH = re.compile(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)')
_BLOCK = re.compile(r'"negativeResponseRate"\s*:')
_DECODER = json.JSONDecoder()


def _stream(html: str) -> str:
    out = []
    for m in _PUSH.finditer(html):
        try:
            out.append(json.loads(m.group(1)))
        except ValueError:
            pass
    return "".join(out)


def parse_hours(text):
    """'5 hours 35 min' -> 5.6; '2 days 3 hours' -> 51.0; '45 min' -> 0.8; None or junk -> None."""
    if not isinstance(text, str):
        return None
    total, found = 0.0, False
    for n, unit in re.findall(r"(\d+(?:\.\d+)?)\s*(day|hour|hr|min)", text.lower()):
        found = True
        total += float(n) * {"day": 24, "hour": 1, "hr": 1, "min": 1 / 60}[unit]
    return round(total, 1) if found else None


def _field(stream: str, start: int, key: str):
    """The JSON value of `key` in the object around `start` (the page puts them side by side)."""
    m = re.compile(r'"%s"\s*:\s*' % re.escape(key)).search(stream, max(0, start - 600), start + 900)
    if not m:
        return None
    try:
        v, _ = _DECODER.raw_decode(stream[m.end():])
        return v
    except ValueError:
        return None


def parse_stated(html: str):
    """{'reply_rate', 'reply_hours', 'note', 'reviews_12m'} from a business page, or None if the page has no statement."""
    st = _stream(html)
    m = _BLOCK.search(st)
    if not m:
        return None
    rate = _field(st, m.start(), "negativeResponseRate")
    hours = parse_hours(_field(st, m.start(), "negativeReplyTime"))
    status = _field(st, m.start(), "status")
    reviews = _field(st, m.start(), "reviewCountLast12Months")
    try:
        rate = None if rate is None else float(rate)
    except (TypeError, ValueError):
        rate = None
    note = None
    if status == "unclaimed":
        # Nobody from the business manages the page, so it cannot reply there at all.
        rate, hours, note = None, None, "Page not claimed by the business"
    elif rate == 0 and hours is None:
        rate, note = None, "Does not respond"
    return {"reply_rate": rate, "reply_hours": hours, "note": note,
            "reviews_12m": reviews if isinstance(reviews, int) else None}


def save_stated(supabase, brand: str, stated) -> bool:
    """Keep the latest statement for this brand. Never raises: the reviews matter more than this."""
    if not stated:
        return False
    try:
        supabase.table("platform_stated_replies").upsert({
            "brand": brand, "platform": "HelloPeter", "reply_rate": stated["reply_rate"],
            "reply_hours": stated["reply_hours"], "note": stated["note"], "read_at": datetime.now(timezone.utc).isoformat(),
        }, on_conflict="brand,platform").execute()
        return True
    except Exception as e:  # noqa: BLE001
        print(f"  ⚠️ {brand}: stated reply rate not saved ({e})")
        return False
