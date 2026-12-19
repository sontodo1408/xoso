"""Đọc/ghi file JSONL, validate bản ghi.

- overwrite_all(): ghi đè toàn bộ file (dùng cho backfill), ghi qua file tạm.
- append_new():    nối các kỳ mới vào cuối file (dùng cho crawl hằng ngày).
File luôn sắp theo mã kỳ tăng dần, mỗi dòng một kỳ.
"""
import json
import os
from datetime import date as _date

from .games import MAX3D_PRIZES, Game


def _validate_max3d(row: dict) -> None:
    prizes = row.get("prizes") or {}
    for name, n in MAX3D_PRIZES:
        vals = prizes.get(name)
        if not vals or len(vals) != n:
            raise ValueError(f"Kỳ {row['draw']}: giải {name} cần {n} số, thấy {vals}")
        for v in vals:
            if not (isinstance(v, str) and len(v) == 3 and v.isdigit()):
                raise ValueError(f"Kỳ {row['draw']}: số 3 chữ số không hợp lệ: {v!r}")
    _date.fromisoformat(row["date"])


def validate(row: dict, game: Game) -> None:
    if game.kind == "max3d":
        return _validate_max3d(row)
    nums = row["numbers"]
    if game.kind == "bingo18":  # 3 số 1-6, có thể trùng, giữ thứ tự quay
        if len(nums) != game.pick or any(not 1 <= n <= game.max_number for n in nums):
            raise ValueError(f"Kỳ {row['draw']}: bộ số không hợp lệ {nums}")
        _date.fromisoformat(row["date"])
        return
    if len(nums) != game.pick or len(set(nums)) != game.pick:
        raise ValueError(f"Kỳ {row['draw']}: bộ số không hợp lệ {nums}")
    if any(not 1 <= n <= game.max_number for n in nums):
        raise ValueError(f"Kỳ {row['draw']}: số ngoài khoảng 1-{game.max_number}: {nums}")
    if nums != sorted(nums):
        raise ValueError(f"Kỳ {row['draw']}: số chưa sắp tăng dần: {nums}")
    if game.has_bonus:
        b = row.get("bonus")
        if b is None or not 1 <= b <= (game.max_bonus or game.max_number):
            raise ValueError(f"Kỳ {row['draw']}: số phụ không hợp lệ: {b}")
    _date.fromisoformat(row["date"])


def _dump(row: dict) -> str:
    return json.dumps(row, ensure_ascii=False, separators=(",", ":"))


def load_all(game: Game) -> list[dict]:
    path = game.data_file
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def last_draw(game: Game) -> int | None:
    rows = load_all(game)
    return int(rows[-1]["draw"]) if rows else None


def overwrite_all(game: Game, rows: list[dict]) -> None:
    """Ghi đè file bằng `rows` (đã sort tăng dần). Ghi file tạm rồi đổi tên."""
    for r in rows:
        validate(r, game)
    game.data_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = game.data_file.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(_dump(r) + "\n")
    os.replace(tmp, game.data_file)


def append_new(game: Game, rows: list[dict]) -> int:
    """Nối các kỳ mới (tăng dần, mới hơn kỳ cuối của file) vào cuối file."""
    if not rows:
        return 0
    for r in rows:
        validate(r, game)

    prev = last_draw(game)
    if prev is not None and int(rows[0]["draw"]) <= prev:
        raise ValueError(f"Kỳ {rows[0]['draw']} không mới hơn kỳ cuối của file ({prev:05d})")

    path = game.data_file
    path.parent.mkdir(parents=True, exist_ok=True)

    # đảm bảo file đang kết thúc bằng xuống dòng trước khi nối
    needs_nl = False
    if path.exists() and path.stat().st_size > 0:
        with path.open("rb") as f:
            f.seek(-1, os.SEEK_END)
            needs_nl = f.read(1) != b"\n"

    with path.open("a", encoding="utf-8", newline="\n") as f:
        if needs_nl:
            f.write("\n")
        for r in rows:
            f.write(_dump(r) + "\n")
    return len(rows)
