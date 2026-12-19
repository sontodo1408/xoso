"""Điểm vào của crawler.

Chạy từ thư mục crawler/:
    python -m src.main                      # hằng ngày: nối kỳ mới vào cuối file
    python -m src.main --backfill           # chưa có file: lấy toàn bộ; đã có: bổ sung kỳ thiếu
    python -m src.main --game power655      # chỉ một game
"""
import argparse
import sys
import time

import requests

from . import storage
from .client import FetchError, fetch_page_html, new_session, polite_sleep, warm_up
from .games import GAMES, Game
from .parser import parse_draws



def crawl_daily(game: Game, session) -> None:
    prev = storage.last_draw(game)
    if prev is None:
        raise SystemExit(f"[{game.key}] Chưa có dữ liệu, hãy chạy --backfill trước.")

    fresh: dict[str, dict] = {}
    for page in range(game.daily_max_pages):
        rows = parse_draws(fetch_page_html(session, game, page), game)
        if not rows:
            break
        new = [r for r in rows if int(r["draw"]) > prev]
        fresh.update({r["draw"]: r for r in new})
        if len(new) < len(rows):  # trang đã chứa kỳ cũ -> các trang sau cũ hết
            break
        polite_sleep(game.delay)
    else:
        print(f"[{game.key}] CẢNH BÁO: hết {game.daily_max_pages} trang vẫn chưa chạm kỳ cũ, "
              "có thể bị lỡ kỳ. Hãy chạy --backfill.")

    ordered = sorted(fresh.values(), key=lambda r: int(r["draw"]))
    if ordered and int(ordered[0]["draw"]) != prev + 1:
        print(f"[{game.key}] CẢNH BÁO: kỳ cuối trong file là {prev:05d} nhưng kỳ mới đầu tiên "
              f"là {ordered[0]['draw']} (thiếu kỳ ở giữa).")
    added = storage.append_new(game, ordered)
    print(f"[{game.key}] +{added} kỳ mới" + (f" (đến {ordered[-1]['draw']})" if added else ""))


COOLDOWN_SECONDS = 120


def _fetch_with_cooldown(session, game: Game, page: int) -> str:
    """Bị 429/lỗi mạng -> nghỉ 2 phút rồi thử lại đúng trang đó, đến khi được."""
    attempt = 0
    while True:
        try:
            return fetch_page_html(session, game, page)
        except requests.exceptions.RequestException:
            attempt += 1
            print(f"[{game.key}] trang {page} bị 429/lỗi mạng, nghỉ {COOLDOWN_SECONDS}s "
                  f"rồi thử lại (lần {attempt})", flush=True)
            time.sleep(COOLDOWN_SECONDS)


def crawl_backfill(game: Game, session) -> None:
    """Chưa có file -> lấy toàn bộ lịch sử. Đã có file -> chỉ lấy phần còn thiếu."""
    if storage.load_all(game):
        _backfill_missing(game, session)
    else:
        _backfill_full(game, session)


def _backfill_missing(game: Game, session) -> None:
    """File đã có: đi từ trang mới nhất, dừng khi gặp kỳ đã có trong file,
    rồi thêm các kỳ chưa có vào file (không tải lại toàn bộ lịch sử)."""
    existing = {r["draw"]: r for r in storage.load_all(game)}
    fresh: dict[str, dict] = {}
    for page in range(game.backfill_max_pages):
        rows = parse_draws(_fetch_with_cooldown(session, game, page), game)
        if not rows:
            break
        new = [r for r in rows if r["draw"] not in existing]
        fresh.update({r["draw"]: r for r in new})
        if len(new) < len(rows):  # gặp kỳ đã trùng -> các trang sau đã có hết
            break
        polite_sleep(game.delay)
    else:
        print(f"[{game.key}] CẢNH BÁO: hết {game.backfill_max_pages} trang vẫn chưa gặp kỳ đã có.")

    if not fresh:
        print(f"[{game.key}] Không có kỳ mới (file có {len(existing)} kỳ)")
        return
    ordered = sorted(fresh.values(), key=lambda r: int(r["draw"]))
    if int(ordered[0]["draw"]) > int(max(existing, key=int)):
        added = storage.append_new(game, ordered)  # trường hợp thường: chỉ nối vào cuối
    else:  # có kỳ lấp vào giữa: ghi lại file từ dữ liệu đã có sẵn (không gọi API thêm)
        merged = sorted({**existing, **fresh}.values(), key=lambda r: int(r["draw"]))
        storage.overwrite_all(game, merged)
        added = len(ordered)
    print(f"[{game.key}] +{added} kỳ mới (đến {ordered[-1]['draw']})")


def _backfill_full(game: Game, session) -> None:
    all_rows: dict[str, dict] = {}
    prev_page_draws: tuple[str, ...] | None = None
    for page in range(game.backfill_max_pages):
        rows = parse_draws(_fetch_with_cooldown(session, game, page), game)
        draws = tuple(r["draw"] for r in rows)
        if not rows or draws == prev_page_draws:  # hết dữ liệu / server lặp lại trang cuối
            break
        all_rows.update({r["draw"]: r for r in rows})
        prev_page_draws = draws
        if page % 10 == 0:
            print(f"[{game.key}] trang {page}, đã có {len(all_rows)} kỳ")
        polite_sleep(game.delay)

    ordered = sorted(all_rows.values(), key=lambda r: int(r["draw"]))
    if not ordered:
        raise SystemExit(f"[{game.key}] Không lấy được kỳ nào, không ghi đè file.")

    existing = len(storage.load_all(game))
    if len(ordered) < existing:
        raise SystemExit(f"[{game.key}] Chỉ lấy được {len(ordered)} kỳ < {existing} kỳ đang có "
                         "trong file. Không ghi đè để tránh mất dữ liệu.")

    # kiểm tra kỳ liên tục
    nums = [int(r["draw"]) for r in ordered]
    missing = sorted(set(range(nums[0], nums[-1] + 1)) - set(nums))
    if missing:
        print(f"[{game.key}] CẢNH BÁO: thiếu {len(missing)} kỳ, ví dụ: {missing[:10]}")

    storage.overwrite_all(game, ordered)
    print(f"[{game.key}] Đã ghi đè {game.data_file} với {len(ordered)} kỳ "
          f"({ordered[0]['draw']} -> {ordered[-1]['draw']})")


def main() -> int:
    # console Windows mặc định cp1252, không in được tiếng Việt
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap =argparse.ArgumentParser(description="Crawl kết quả Vietlott")
    ap.add_argument("--backfill", action="store_true", help="chưa có file: lấy toàn bộ lịch sử; đã có: chỉ bổ sung kỳ còn thiếu")
    ap.add_argument("--game", choices=sorted(GAMES), help="chỉ crawl một game (mặc định: tất cả)")
    args = ap.parse_args()

    failed = False
    session = new_session()
    for key, game in GAMES.items():
        if args.game not in (None, key):
            continue
        try:
            warm_up(session, game)
            (crawl_backfill if args.backfill else crawl_daily)(game, session)
        except (FetchError, ValueError, OSError) as e:  # một game lỗi không làm hỏng game khác
            print(f"[{key}] LỖI: {e}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
