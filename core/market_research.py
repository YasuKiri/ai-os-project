import requests


# =========================================================
# ■ SAFE REQUEST
# =========================================================
def safe_get(url, headers=None, timeout=10):
    try:
        res = requests.get(url, headers=headers or {}, timeout=timeout)

        return {
            "status": res.status_code,
            "text": res.text[:3000],
            "ok": res.status_code == 200,
            "source": url
        }

    except Exception as e:
        return {
            "status": 0,
            "text": "",
            "ok": False,
            "source": url,
            "error": str(e)
        }


# =========================================================
# ■ REDDIT
# =========================================================
def fetch_reddit_posts():
    url = "https://www.reddit.com/r/Entrepreneur/top.json?limit=10"

    headers = {
        "User-Agent": "ai-os/1.0"
    }

    try:
        res = requests.get(url, headers=headers, timeout=10)

        if res.status_code != 200:
            return []

        data = res.json()
        posts = []

        for child in data.get("data", {}).get("children", []):
            post = child.get("data", {})

            title = post.get("title", "")
            text = post.get("selftext", "") or title

            posts.append({
                "title": title[:200],
                "text": text[:1000],
                "source": "reddit"
            })

        return posts

    except Exception:
        return []


# =========================================================
# ■ HACKER NEWS
# =========================================================
def fetch_hackernews():
    try:
        ids = requests.get(
            "https://hacker-news.firebaseio.com/v0/topstories.json",
            timeout=10
        ).json()[:10]

        posts = []

        for i in ids:
            item = requests.get(
                f"https://hacker-news.firebaseio.com/v0/item/{i}.json",
                timeout=10
            ).json()

            if not item:
                continue

            title = item.get("title", "")

            posts.append({
                "title": title[:200],
                "text": title,
                "source": "hackernews"
            })

        return posts

    except Exception:
        return []


# =========================================================
# ■ MASTER FETCH
# =========================================================
def fetch_market_posts():
    posts = []

    posts += fetch_reddit_posts()
    posts += fetch_hackernews()

    cleaned = []

    for p in posts:
        if not isinstance(p, dict):
            continue

        title = str(p.get("title", "")).strip()
        text = str(p.get("text", "")).strip()

        if not title:
            continue

        cleaned.append({
            "title": title,
            "text": text,
            "source": p.get("source", "unknown")
        })

    return cleaned