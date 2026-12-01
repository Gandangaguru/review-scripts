from config_apps import (
    SA_APPS, REVIEWS_PER_APP, COUNTRY_CODE, LANG_CODE, MIN_REVIEW_DATE,
)
from scrapers.google_play_scraper import fetch_google_play_reviews
# Apple App Store scraping is ON HOLD: it relies on scraping an undocumented
# auth token out of Apple's page/JS bundles, and Apple has since changed that
# structure, breaking token extraction for every app. Re-enable this import
# and the block below once a working approach is found.
# from scrapers.apple_store_scraper import fetch_apple_store_reviews
from pipeline.supabase_upsert import upsert_appstore_reviews, supabase, _business_id, INDUSTRY_MAP
from loguru import logger
from datetime import datetime, timedelta, timezone

# History catch-up (Kev, 2026-12-01): every app is read back DEFAULT_HISTORY_DAYS (or its
# own "history_days") while its brand's stored Google Play reviews don't reach that far
# (within a week). Brands that already have the history are untouched, so in practice
# this only fires for newly added apps.
# Decided once per brand at the start of the run, so a brand with two apps (MultiChoice:
# DStv Stream and MyDStv) catches up on both. Capped (global) apps never catch up:
# their 500 newest would just be re-read every week.
SLACK_DAYS = 7
DEFAULT_HISTORY_DAYS = 60  # Kev, 2026-12-01: any new app goes back 60 days on its first run


def history_behind(apps):
    behind = {}
    for app in apps:
        days = app.get("history_days", DEFAULT_HISTORY_DAYS)
        if not days or app.get("max_reviews") or app["brand_name"] in behind:
            continue
        start = datetime.now(timezone.utc) - timedelta(days=int(days))
        try:
            sector = app.get("sector")
            biz = _business_id(app["brand_name"], INDUSTRY_MAP.get(sector, (sector or "").title()))
            got = (supabase.table("reviews").select("date_posted")
                   .eq("business_id", biz).eq("source", "Google Play")
                   .order("date_posted").limit(1).execute().data)
            oldest = datetime.fromisoformat(got[0]["date_posted"].replace("Z", "+00:00")) if got else None
            if oldest is None or oldest > start + timedelta(days=SLACK_DAYS):
                behind[app["brand_name"]] = start.strftime("%Y-%m-%d")
        except Exception as e:
            logger.warning(f"History check failed for {app['brand_name']}: {e}")
    return behind


def main():
    logger.info(f"Collecting reviews dated on/after {MIN_REVIEW_DATE}")
    behind = history_behind(SA_APPS)
    for brand, start in behind.items():
        logger.info(f"↺ {brand}: catching up Google Play history from {start}")

    for app in SA_APPS:
        all_records = []

        if app.get("google_play_id"):
            gp_records = fetch_google_play_reviews(
                app_id=app["google_play_id"],
                brand_name=app["brand_name"],
                country=COUNTRY_CODE,
                lang=LANG_CODE,
                count=app.get("max_reviews"),  # None = whole window (SA apps)
                min_date=behind.get(app["brand_name"], MIN_REVIEW_DATE),
            )
            all_records.extend(gp_records)

        # Apple App Store — on hold, see import comment above.
        # if app.get("apple_app_id") and app.get("apple_app_name"):
        #     as_records = fetch_apple_store_reviews(
        #         app_id=app["apple_app_id"],
        #         app_name=app["apple_app_name"],
        #         brand_name=app["brand_name"],
        #         country=COUNTRY_CODE,
        #         count=REVIEWS_PER_APP,
        #         min_date=MIN_REVIEW_DATE,
        #     )
        #     all_records.extend(as_records)

        # Enrich each review with sector and country from config
        for r in all_records:
            r["sector"] = app.get("sector")
            r["country"] = app.get("country", COUNTRY_CODE)

        upsert_appstore_reviews(all_records)
        logger.info(
            f"✅ Completed: {app['brand_name']} — {len(all_records)} total records"
        )


if __name__ == "__main__":
    main()
