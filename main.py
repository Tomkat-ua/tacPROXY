import os
import requests
from fastapi import FastAPI, HTTPException, Request
from dotenv import load_dotenv
from typing import Any

load_dotenv()

BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://v5nucpbp.g15.te.mod.gov.ua/kw_api/custom/",
).rstrip("/") + "/"

API_KEY = os.getenv("API_KEY", "")
HEADERS = {
    "Api-Key": os.getenv("API_KEY", ""),
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0",
}

app = FastAPI(title="Odoo Stock Flat Proxy")


def get_local_api_url(request: Request) -> str:
    base = str(request.base_url).rstrip("/")
    return f"{base}/api/"


def replace_base_url(items: list[dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    local_url = get_local_api_url(request)
    for item in items:
        src = item.get("original_url") or item.get("url") or ""
        item["url"] = src.replace(BASE_URL, local_url, 1)
    return items


@app.get("/api/")
def get_api_list(request: Request):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="API_KEY is not set")
    target_url = f"{BASE_URL}api.list"
    resp = requests.get(
        target_url,
        headers=HEADERS,
        params=dict(request.query_params),
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()

    if isinstance(payload, list):
        return replace_base_url(payload, request)

    if isinstance(payload, dict):
        for key in ("content", "data", "items", "records"):
            if isinstance(payload.get(key), list):
                payload[key] = replace_base_url(payload[key], request)
                return payload

    return payload


@app.get("/api/{api_name:path}")
def proxy_api(api_name: str, request: Request):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="API_KEY is not set")

    target_url = f"{BASE_URL}{api_name.lstrip('/')}"

    resp = requests.get(
        target_url,
        headers=HEADERS,
        params=dict(request.query_params),
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()

    if isinstance(payload, dict):
        for key in ("content", "data", "items", "records"):
            if isinstance(payload.get(key), list):
                return payload[key]

    return payload if isinstance(payload, list) else []