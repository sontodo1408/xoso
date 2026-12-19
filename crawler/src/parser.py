"""HTML bảng kết quả -> danh sách bản ghi (dict)."""
import re
from datetime import datetime

from bs4 import BeautifulSoup

from .games import MAX3D_PRIZES, Game


def parse_draws(html: str, game: Game) -> list[dict]:
    """Trả về các kỳ trong trang, giữ nguyên thứ tự trên trang (mới -> cũ)."""
    if game.kind == "max3d":
        return _parse_max3d(html)
    if game.kind == "keno":
        return _parse_keno(html, game)
    if game.kind == "bingo18":
        return _parse_bingo18(html, game)
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict] = []
    for tr in soup.select("tbody tr"):
        tds = tr.find_all("td")
        if len(tds) < 3:
            continue
        date = datetime.strptime(tds[0].get_text(strip=True), "%d/%m/%Y").date().isoformat()
        draw = tds[1].get_text(strip=True)  # giữ chuỗi, vd "01420"
        # span.bong_tron chỉ khớp quả bóng, không khớp dấu phân cách "bong_tron-sperator"
        vals = [int(s.get_text(strip=True)) for s in tds[2].select("span.bong_tron")]

        expected = game.pick + (1 if game.has_bonus else 0)
        if len(vals) != expected:
            raise ValueError(f"Kỳ {draw}: cần {expected} số, thấy {len(vals)}: {vals}")

        row = {"draw": draw, "date": date, "numbers": sorted(vals[: game.pick])}
        if game.has_bonus:
            row["bonus"] = vals[game.pick]
        rows.append(row)
    return rows


_DRAW_RE = re.compile(r"Kỳ quay:\s*(\S+)\s*\|\s*Ngày:\s*(\d{2}/\d{2}/\d{4})")


def _parse_max3d(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict] = []
    for td in soup.select("tbody tr td"):
        m = _DRAW_RE.search(td.get_text(" ", strip=True))
        if not m:
            continue
        draw = m.group(1)
        date = datetime.strptime(m.group(2), "%d/%m/%Y").date().isoformat()
        # mỗi số 3 chữ số nằm trong một div.day_so_ket_qua_v2, theo thứ tự giải
        nums = ["".join(s.get_text(strip=True) for s in d.select("span.bong_tron"))
                for d in td.select("div.day_so_ket_qua_v2")]
        expected = sum(n for _, n in MAX3D_PRIZES)
        if len(nums) != expected:
            raise ValueError(f"Kỳ {draw}: cần {expected} số, thấy {len(nums)}: {nums}")
        prizes, i = {}, 0
        for name, n in MAX3D_PRIZES:
            prizes[name] = nums[i:i + n]
            i += n
        rows.append({"draw": draw, "date": date, "prizes": prizes})
    return rows


def _parse_keno(html: str, game: Game) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict] = []
    for tr in soup.select("tbody tr"):
        tds = tr.find_all("td")  # dòng tiêu đề dùng <th> nên bị bỏ qua
        if len(tds) < 2:
            continue
        links = tds[0].find_all("a")
        date = datetime.strptime(links[0].get_text(strip=True), "%d/%m/%Y").date().isoformat()
        draw = links[1].get_text(strip=True).lstrip("#")
        nums = sorted(int(s.get_text(strip=True)) for s in tds[1].select("span.bong_tron"))
        if len(nums) != game.pick:
            raise ValueError(f"Kỳ {draw}: cần {game.pick} số, thấy {len(nums)}: {nums}")
        rows.append({"draw": draw, "date": date, "numbers": nums})
    return rows


def _parse_bingo18(html: str, game: Game) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict] = []
    for tr in soup.select("tbody tr"):
        tds = tr.find_all("td")  # dòng tiêu đề dùng <th> nên bị bỏ qua
        if len(tds) < 3:
            continue
        links = tds[0].find_all("a")
        date = datetime.strptime(links[0].get_text(strip=True), "%d/%m/%Y").date().isoformat()
        draw = links[1].get_text(strip=True).lstrip("#")
        # giữ nguyên thứ tự quay (không sort)
        nums = [int(s.get_text(strip=True)) for s in tds[1].select("span.bong_tron_bingo")]
        if len(nums) != game.pick:
            raise ValueError(f"Kỳ {draw}: cần {game.pick} số, thấy {len(nums)}: {nums}")
        total = int(tds[2].get_text(strip=True))
        if total != sum(nums):
            raise ValueError(f"Kỳ {draw}: tổng {total} không khớp {nums}")
        rows.append({"draw": draw, "date": date, "numbers": nums})
    return rows
