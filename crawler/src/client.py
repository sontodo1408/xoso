"""Tải một trang kết quả từ Vietlott (AjaxPro) và trả về HTML của bảng kết quả."""
import json
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .games import Game

TIMEOUT = 20
USER_AGENT = "Mozilla/5.0 (compatible; xoso-stats-crawler)"


class FetchError(RuntimeError):
    pass


def new_session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    retry = Retry(
        total=3,
        backoff_factor=1.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=None,  # retry cả POST
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    return s


def warm_up(session: requests.Session, game: Game) -> None:
    """GET trang kết quả một lần để nhận cookie phiên."""
    session.get(game.page_url, timeout=TIMEOUT).raise_for_status()


def build_payload(game: Game, page_index: int) -> dict:
    """Body JSON gửi tới AjaxPro (khớp payload thật bắt từ DevTools)."""
    payload = {
        "ORenderInfo": {
            "SiteId": "main.frontend.vi",
            "SiteAlias": "main.vi",
            "UserSessionId": "",
            "SiteLang": "vi",
            "IsPageDesign": False,
            "ExtraParam1": "",
            "ExtraParam2": "",
            "ExtraParam3": "",
            "SiteURL": "",
            "WebPage": None,
            "SiteName": "Vietlott",
            "OrgPageAlias": None,
            "PageAlias": None,
            "FullPageAlias": None,
            "RefKey": None,
            "System": 1,
        },
        "PageIndex": page_index,  # bắt đầu từ 0
    }
    if game.kind in ("keno", "bingo18"):
        payload.update({"GameId": game.game_id, "GameDrawNo": "", "number": "",
                        "DrawDate": "", "ProcessType": 0, "OddEven": 2,
                        "UpperLower": 2,
                        "TotalRow": 1_000_000})  # 0 -> server không trả trang >0
    elif game.kind == "max3d":
        payload.update({"GameId": game.game_id, "GameDrawId": "", "number01": "",
                        "number02": ""})
        if game.send_check_multi:
            payload["CheckMulti"] = 0
    else:
        payload.update({
            "Key": game.ajax_key,
            "GameDrawId": "",
            "ArrayNumbers": [[""] * game.array_width for _ in range(game.array_rows)],
            "CheckMulti": False,
        })
    return payload


def fetch_page_html(session: requests.Session, game: Game, page_index: int) -> str:
    resp = session.post(
        game.endpoint,
        data=json.dumps(build_payload(game, page_index)),
        headers={
            "Content-Type": "text/plain; charset=UTF-8",
            "X-AjaxPro-Method": game.ajax_method,
            "Referer": game.page_url,
            "Origin": "https://vietlott.vn",
        },
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    try:
        body = resp.json()
    except ValueError as e:
        raise FetchError(f"Response không phải JSON: {resp.text[:200]!r}") from e

    if body.get("error"):
        raise FetchError(f"AjaxPro báo lỗi: {body['error']}")
    value = body.get("value") or {}
    if value.get("Error"):
        raise FetchError(f"Server báo lỗi: {value.get('InfoMessage')}")
    html = value.get("HtmlContent")
    if html is None:
        raise FetchError(f"Thiếu value.HtmlContent: {str(body)[:200]}")
    return html


def polite_sleep(seconds: float = 1.5) -> None:
    time.sleep(seconds)
