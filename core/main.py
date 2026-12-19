import asyncio, os, re
from datetime import datetime, timedelta
from playwright.async_api import async_playwright

from platform_upsert import save_platform_reviews, make_row, MIN_REVIEW_DATE, supabase, _business_id
from config_businesses import HELLOPETER_BUSINESSES
from hellopeter_stated import parse_stated, save_stated

# Date window. For a backfill, set HP_FROM / HP_TO (YYYY-MM-DD, HP_TO inclusive).
# Left blank (the weekly schedule), it uses the normal rolling window.
DATE_FROM = datetime.fromisoformat(os.getenv("HP_FROM") or MIN_REVIEW_DATE)
MANUAL_WINDOW = bool(os.getenv("HP_FROM"))

# History catch-up (Kev, 2026-12-01). A brand with "history_from"/"history_days" in
# config_businesses is read back that far when its stored HelloPeter reviews don't
# yet reach it. Once they do, it is back on the normal 10-day window, so this costs
# pages only the first time. HP_BACKFILL_PAGES caps the catch-up pages per run so a
# run stays well inside the job's time limit; brands not reached catch up next week.
BACKFILL_PAGES = int(os.getenv("HP_BACKFILL_PAGES") or 1500)
SLACK_DAYS = 7  # "reaches the start" allows a week, since a brand may simply have had no reviews that week
# HelloPeter's review list only pages back about two months (1 Dec 2026 run: every
# catch-up stopped at 1-6 Oct with "page didn't load"). Asking for more just re-reads
# the same pages every week, so a history start older than this is moved up to it.
HP_REACHABLE_DAYS = int(os.getenv("HP_REACHABLE_DAYS") or 60)
DATE_TO = (datetime.fromisoformat(os.getenv("HP_TO")) + timedelta(days=1)
           if os.getenv("HP_TO") else datetime.max)

MAX_PAGES = int(os.getenv("HP_MAX_PAGES") or 200)  # safety cap per brand (8 reviews a page)

# Optional filter for a targeted backfill: HP_ONLY="Telecoms,Banking" or
# "KFC,Vodacom" (industries or brand names, comma-separated, any case).
# Blank = every brand, which is what the weekly schedule uses.
_ONLY = {x.strip().lower() for x in (os.getenv("HP_ONLY") or "").split(",") if x.strip()}
_ALIASES = {"isp": "telecoms", "telecom": "telecoms", "telco": "telecoms", "fuel": "filling station"}
_ONLY = {_ALIASES.get(x, x) for x in _ONLY}


def selected(biz):
    if not _ONLY:
        return True
    industry = _ALIASES.get(biz["industry"].lower(), biz["industry"].lower())
    return industry in _ONLY or biz["brand_name"].lower() in _ONLY
UUID_RE = re.compile(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$")

USER_AGENT = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
              '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')

# Reads every review card on the current page of a brand's HelloPeter profile.
EXTRACT_JS = r"""
() => [...document.querySelectorAll('.space-y-4 > div')]
  .filter(c => c.querySelector('a[href*="/reviews/"]'))
  .map(c => {
    const d = c.querySelector('.sm\\:flex') || c;
    const href = d.querySelector('a[href*="/reviews/"]').getAttribute('href');
    const stars = [...d.querySelectorAll('svg.lucide-star')];
    const spans = [...d.querySelectorAll('span.text-xs')].map(s => s.textContent.trim());
    return {
      href,
      author: d.querySelector('a.font-semibold')?.textContent.trim() || null,
      date: spans[spans.length - 1] || '',
      title: d.querySelector('h3')?.textContent.trim() || null,
      text: d.querySelector('p.text-sm')?.textContent.trim() || '',
      rating: stars.filter(s => getComputedStyle(s).color !== 'rgb(229, 231, 235)').length,
    };
  })
"""

WAIT_NEW_PAGE_JS = """
(prev) => {
  const a = document.querySelector('.space-y-4 > div a[href*="/reviews/"]');
  return a && a.getAttribute('href') !== prev;
}
"""


def history_start(biz):
    if biz.get("history_from"):
        start = datetime.fromisoformat(biz["history_from"])
    elif biz.get("history_days"):
        start = datetime.now() - timedelta(days=int(biz["history_days"]))
    else:
        return None
    floor = (datetime.now() - timedelta(days=HP_REACHABLE_DAYS)).replace(hour=0, minute=0, second=0, microsecond=0)
    return max(start, floor)


def needs_history(biz, start):
    """True when the brand's stored HelloPeter reviews don't reach back to start."""
    biz_id = _business_id(biz["brand_name"], biz["industry"])
    resp = (supabase.table("reviews").select("date_posted")
            .eq("business_id", biz_id).eq("source", "HelloPeter")
            .order("date_posted").limit(1).execute())
    if not resp.data:
        return True
    oldest = datetime.fromisoformat(resp.data[0]["date_posted"][:10])
    return oldest > start + timedelta(days=SLACK_DAYS)


async def scrape_brand(page, slug, industry, brand_name, date_from=None, max_pages=MAX_PAGES):
    date_from = date_from or DATE_FROM
    rows, seen = [], set()
    await page.goto(f"https://www.hellopeter.com/{slug}", wait_until="domcontentloaded", timeout=60000)
    try:
        await page.wait_for_selector('a[href*="/reviews/"]', timeout=20000)
    except Exception:
        print(f"  ⚠️ {brand_name}: no reviews found on page (check slug '{slug}')")
        return rows, 0
    # HelloPeter's own reply rate for this brand, read once per run from the first page (Kev, 2026-12-19).
    try:
        stated = parse_stated(await page.content())
        if save_stated(supabase, brand_name, stated):
            said = stated["note"] or "%.0f%% of complaints answered" % stated["reply_rate"]
            print(f"  ↩ {brand_name}: HelloPeter states {said}")
    except Exception as e:  # noqa: BLE001
        print(f"  ⚠️ {brand_name}: stated reply rate not read ({e})")

    oldest = None
    for page_no in range(1, max_pages + 1):
        cards = await page.evaluate(EXTRACT_JS)
        if not cards:
            break
        for c in cards:
            m = UUID_RE.search(c["href"])
            if not m or m.group(1) in seen:
                continue
            seen.add(m.group(1))
            try:
                dt = datetime.strptime(c["date"], "%d %b %Y, %H:%M")
            except ValueError:
                continue
            oldest = dt if oldest is None or dt < oldest else oldest
            if date_from <= dt < DATE_TO:
                rows.append(make_row(
                    source="HelloPeter",
                    platform_review_id=m.group(1),
                    brand_name=brand_name,
                    reviewer_name=c["author"],
                    rating=c["rating"] or None,
                    review_title=c["title"],
                    review_text=c["text"],
                    review_date=dt.strftime("%Y-%m-%dT%H:%M:00+02:00"),
                    review_url="https://www.hellopeter.com" + c["href"], source_url_exact=True,
                    industry=industry,
                ))
        if oldest and oldest < date_from:
            break  # newest-first: we've gone past the window

        nxt = page.get_by_role("button", name="Next")
        if await nxt.count() == 0 or await nxt.first.is_disabled():
            break
        await nxt.first.evaluate("b => b.click()")  # JS click: ad banners can't block it
        try:
            await page.wait_for_function(WAIT_NEW_PAGE_JS, arg=cards[0]["href"], timeout=20000)
        except Exception:
            print(f"  ⚠️ {brand_name}: page {page_no + 1} didn't load, stopping here")
            break

    reached = oldest.strftime("%Y-%m-%d") if oldest else "n/a"
    print(f"  {brand_name}: {page_no} pages read, oldest review seen {reached}")
    return rows, page_no


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent=USER_AGENT, locale="en-ZA")
        page = await context.new_page()

        to_label = os.getenv("HP_TO") or "today"
        print(f"Scraping up to {len(HELLOPETER_BUSINESSES)} brands, window {DATE_FROM.date()} → {to_label}")
        brands = [b for b in HELLOPETER_BUSINESSES if selected(b)]
        if _ONLY:
            print(f"HP_ONLY={sorted(_ONLY)} → {len(brands)} of {len(HELLOPETER_BUSINESSES)} brands")
        budget = BACKFILL_PAGES
        for biz in brands:
            date_from, max_pages = DATE_FROM, MAX_PAGES
            start = None if MANUAL_WINDOW else history_start(biz)
            if start and start < DATE_FROM:
                try:
                    behind = needs_history(biz, start)
                except Exception as e:
                    print(f"  ⚠️ {biz['brand_name']}: history check failed ({e}), normal window")
                    behind = False
                if behind and budget > 0:
                    date_from, max_pages = start, min(budget, 2000)
                    print(f"  ↺ {biz['brand_name']}: catching up history from {start.date()} (page budget left {budget})")
                elif behind:
                    print(f"  ↺ {biz['brand_name']}: history behind, page budget used up, catches up next run")
            try:
                rows, pages = await scrape_brand(page, biz["slug"], biz["industry"], biz["brand_name"], date_from, max_pages)
                if date_from != DATE_FROM:
                    budget -= pages
            except Exception as e:
                print(f"  ⚠️ {biz['brand_name']}: {e}")
                continue
            saved = save_platform_reviews(rows)
            print(f"  ✅ {biz['brand_name']} → {saved} new reviews saved ({len(rows)} in window)")

        await browser.close()


asyncio.run(main())
