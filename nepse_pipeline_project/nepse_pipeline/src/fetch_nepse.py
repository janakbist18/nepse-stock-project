import requests
import pandas as pd

BASE_URL = "https://www.sharesansar.com/index-history-data"


def fetch_nepse_index(start_date, end_date):
    session = requests.Session()

    browser_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.sharesansar.com/",
    }

    # Open page first to get session/cookies
    session.get(BASE_URL, headers=browser_headers, timeout=30)

    ajax_headers = {
        "User-Agent": browser_headers["User-Agent"],
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "en-US,en;q=0.9",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": BASE_URL,
    }

    params = {
        "index_id": 12,
        "from": start_date,
        "to": end_date,
        "draw": 1,
        "start": 0,
        "length": 500,
        "search[value]": "",
        "search[regex]": "false",
        "order[0][column]": 8,
        "order[0][dir]": "desc",
    }

    resp = session.get(BASE_URL, params=params, headers=ajax_headers, timeout=30)
    resp.raise_for_status()

    payload = resp.json()
    rows = payload.get("data", [])

    return pd.DataFrame(rows)