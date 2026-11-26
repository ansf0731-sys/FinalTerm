"""F2 retrieval layer: search image-blog posts in the Django SQLite database.

QODER-ADD file: ai/retrieval.py
- Read-only access to PhotoBlogServer/db.sqlite3 (no Django import needed).
- Parses natural-language time hints (today/yesterday/evening...) and keywords.
- Returns structured rows used as LLM context and for image citations (image_id).
"""
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB = BASE_DIR.parent / "PhotoBlogServer" / "db.sqlite3"
DB_PATH = os.environ.get("PHOTOBLOG_DB", str(DEFAULT_DB))
MEDIA_BASE = os.environ.get("PHOTOBLOG_MEDIA_BASE", "http://127.0.0.1:8000")

# Korean / Chinese / English -> COCO class name used by the YOLO service
CLASS_HINTS = {
    "person": "person", "사람": "person", "인물": "person", "사람들": "person", "人": "person", "行人": "person",
    "bus": "bus", "버스": "bus", "버스들": "bus", "公交": "bus", "巴士": "bus",
    "tie": "tie", "넥타이": "tie", "领带": "tie",
    "car": "car", "자동차": "car", "차": "car", "汽车": "car", "车": "car",
    "dog": "dog", "개": "dog", "강아지": "dog", "狗": "dog",
    "bag": "handbag", "가방": "handbag", "handbag": "handbag", "backpack": "backpack", "背包": "backpack",
    "자전거": "bicycle", "bicycle": "bicycle", "自行车": "bicycle",
}

STOPWORDS = {
    "어제", "오늘", "아침", "저녁", "오후", "오전", "밤", "새벽", "그제",
    "昨天", "今天", "前天", "早上", "上午", "下午", "晚上", "傍晚", "深夜", "凌晨",
    "yesterday", "today", "morning", "evening", "afternoon", "night",
    "사진", "이미지", "사진들", "검색", "보여줘", "찾아줘", "관련", "침입", "침입자", "감지",
    "照片", "图片", "图像", "搜索", "查找", "入侵", "有關", "相关", "的", "吗", "吗?",
    "photo", "photos", "image", "images", "show", "find", "search", "intrusion", "intruder",
    "그리고", "에서", "에", "의", "좀", "해줘", "해", "줘", "있는", "있", "거",
}

TIME_RANGES = {
    "morning": (5, 12), "아침": (5, 12), "오전": (5, 12), "早上": (5, 12), "上午": (5, 12),
    "afternoon": (12, 18), "오후": (12, 18), "下午": (12, 18),
    "evening": (17, 24), "저녁": (17, 24), "傍晚": (17, 24), "晚上": (17, 24),
    "night": (21, 24), "밤": (21, 24), "深夜": (21, 24), "새벽": (0, 5), "凌晨": (0, 5),
}


def _connect():
    return sqlite3.connect("file:%s?mode=ro" % Path(DB_PATH).as_posix(), uri=True)


def _parse_date(question):
    today = datetime.now().date()
    if any(token in question for token in ("오늘", "今天", "today")):
        return today
    if any(token in question for token in ("어제", "昨天", "yesterday")):
        return today - timedelta(days=1)
    if any(token in question for token in ("그제", "前天")):
        return today - timedelta(days=2)

    match = re.search(r"(20\d{2})[-./년]\s*(\d{1,2})[-./월]\s*(\d{1,2})", question)
    if match:
        try:
            return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3))).date()
        except ValueError:
            return None
    match = re.search(r"(\d{1,2})월\s*(\d{1,2})일", question)
    if match:
        try:
            return datetime(today.year, int(match.group(1)), int(match.group(2))).date()
        except ValueError:
            return None
    return None


def _parse_hours(question):
    for token, hour_range in TIME_RANGES.items():
        if token in question.lower():
            return hour_range
    return None


def _parse_keywords(question):
    lowered = question.lower()
    keywords = []
    for token, class_name in CLASS_HINTS.items():
        if token in lowered:
            keywords.append(class_name)
    if "5799" in question:
        keywords.append("5799")

    # Free-text tokens (Korean/Chinese) as a fallback signal
    for token in re.findall(r"[가-힣]{2,}|[\u4e00-\u9fff]{2,}|[a-zA-Z]{3,}", question):
        low = token.lower()
        if low in STOPWORDS or token in STOPWORDS:
            continue
        if token in keywords or low in [k.lower() for k in keywords]:
            continue
        if low in ("person", "bus", "tie", "car", "dog", "handbag", "backpack", "bicycle"):
            continue
        keywords.append(token)

    # Keep order, drop duplicates
    seen = set()
    unique = []
    for keyword in keywords:
        key = keyword.lower()
        if key not in seen:
            seen.add(key)
            unique.append(keyword)
    return unique


def parse_question(question):
    return {
        "date": _parse_date(question),
        "hour_range": _parse_hours(question),
        "keywords": _parse_keywords(question),
    }


def _to_local(created_date):
    try:
        naive = datetime.fromisoformat(created_date)
    except (TypeError, ValueError):
        return None
    if naive.tzinfo is None:
        # Django auto_now_add stores UTC in SQLite -> convert to the local timezone
        naive = naive.replace(tzinfo=timezone.utc)
    return naive.astimezone()


def search_posts(question, limit=10):
    """Return matching posts as dicts with image_id (post id) and image_url."""
    filters = parse_question(question)
    try:
        connection = _connect()
    except sqlite3.Error as exc:
        print("[retrieval] DB open failed: %s" % exc)
        return []

    try:
        rows = connection.execute(
            "SELECT id, title, text, image, created_date FROM blog_post ORDER BY created_date DESC"
        ).fetchall()
    except sqlite3.Error as exc:
        print("[retrieval] query failed: %s" % exc)
        return []
    finally:
        connection.close()

    results = []
    requires_owner = any(str(keyword) == "5799" for keyword in filters["keywords"])
    for post_id, title, text, image, created_date in rows:
        local_ts = _to_local(created_date)
        if local_ts is None:
            continue
        if filters["date"] and local_ts.date() != filters["date"]:
            continue
        if filters["hour_range"] and not (filters["hour_range"][0] <= local_ts.hour < filters["hour_range"][1]):
            continue

        haystack = ("%s %s" % (title or "", text or "")).lower()
        if requires_owner and "5799" not in haystack:  # QODER-ADD: owner-tag evidence filter
            continue
        score = 0
        for keyword in filters["keywords"]:
            if keyword.lower() in haystack:
                score += 3 if keyword == "5799" else 2
        if filters["keywords"] and score == 0:
            continue

        image_url = "%s/media/%s" % (MEDIA_BASE.rstrip("/"), image) if image else ""
        results.append({
            "image_id": post_id,
            "title": title,
            "text": text,
            "created_date": local_ts.strftime("%Y-%m-%d %H:%M:%S"),
            "image_url": image_url,
            "score": score,
        })

    results.sort(key=lambda item: (item["score"], item["created_date"]), reverse=True)
    return results[:limit]


def get_post(image_id):
    try:
        connection = _connect()
    except sqlite3.Error:
        return None
    try:
        row = connection.execute(
            "SELECT id, title, text, image, created_date FROM blog_post WHERE id = ?", (image_id,)
        ).fetchone()
    finally:
        connection.close()
    if not row:
        return None
    post_id, title, text, image, created_date = row
    local_ts = _to_local(created_date)
    image_url = "%s/media/%s" % (MEDIA_BASE.rstrip("/"), image) if image else ""
    return {
        "image_id": post_id,
        "title": title,
        "text": text,
        "created_date": local_ts.strftime("%Y-%m-%d %H:%M:%S") if local_ts else created_date,
        "image_url": image_url,
    }


def count_posts():
    try:
        connection = _connect()
    except sqlite3.Error:
        return 0
    try:
        return connection.execute("SELECT COUNT(*) FROM blog_post").fetchone()[0]
    finally:
        connection.close()


if __name__ == "__main__":
    import json
    import sys

    query = " ".join(sys.argv[1:]) or "5799 person"
    print("filters:", parse_question(query))
    print(json.dumps(search_posts(query), ensure_ascii=False, indent=2))