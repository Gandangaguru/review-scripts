import time
from datetime import datetime
from google_play_scraper import Sort, reviews
from loguru import logger


BATCH = 200            # reviews per request to Google Play
SAFETY_CAP = 5000      # never read more than this per app per run


def fetch_google_play_reviews(app_id: str, brand_name: str, country: str = "za",
                               lang: str = "en", count: int = None,
                               min_date: str = None) -> list:
    """Newest first, paging until the review dates pass min_date.

    count: the most reviews to keep for this app per run. None = no limit (the
    whole window), used for South African apps. Global apps (Netflix, Disney+ ...)
    are not geo-located, so they get a cap (Kev, 2026-12-01: 500).
    """
    logger.info(f"[Google Play] Scraping: {brand_name} | {app_id}"
                + (f" (cap {count})" if count else ""))
    results = []
    cutoff = datetime.fromisoformat(min_date) if min_date else None
    skipped = 0
    limit = min(count or SAFETY_CAP, SAFETY_CAP)

    try:
        raw_reviews, token, done = [], None, False
        while not done and len(raw_reviews) < limit:
            batch, token = reviews(
                app_id,
                lang=lang,
                country=country,
                sort=Sort.NEWEST,
                count=min(BATCH, limit - len(raw_reviews)),
                continuation_token=token,
            )
            raw_reviews.extend(batch)
            oldest = batch[-1].get("at") if batch else None
            done = (not batch or token is None or getattr(token, "token", "x") is None
                    or (cutoff is not None and oldest is not None and oldest < cutoff))

        for r in raw_reviews:
            if cutoff and r.get("at") and r["at"] < cutoff:
                skipped += 1
                continue
            results.append({
                "source":           "google_play",
                "brand_name":       brand_name,
                "external_app_id":  app_id,
                "review_id":        r.get("reviewId", ""),
                "author_name":      r.get("userName", ""),
                "rating":           r.get("score"),
                "review_title":     None,
                "review_text":      r.get("content", ""),
                "review_date":      r.get("at").isoformat() if r.get("at") else None,
                "app_version":      r.get("reviewCreatedVersion", ""),
                "thumbs_up":        r.get("thumbsUpCount", 0),
                "developer_reply":  r.get("replyContent", ""),
                "country":          country.upper(),
                "sentiment_label":  None,
            })

        logger.success(f"[Google Play] {len(results)} reviews fetched for {brand_name}"
                       + (f" ({skipped} skipped, older than {min_date})" if skipped else ""))

    except Exception as e:
        logger.error(f"[Google Play] Failed for {brand_name} ({app_id}): {e}")

    time.sleep(2)
    return results
