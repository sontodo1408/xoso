"""Cấu hình từng loại xổ số.

Thêm game mới = thêm một mục Game vào GAMES (và, nếu giao diện khác, thêm parser).
"""
from dataclasses import dataclass
from pathlib import Path

# D:\sontodo\xoso\data
DATA_DIR = Path(__file__).resolve().parents[2] / "data"

BASE_URL = "https://vietlott.vn"


@dataclass(frozen=True)
class Game:
    key: str              # tên ngắn, dùng cho --game và tên file
    name: str             # tên hiển thị
    page_url: str         # trang kết quả (GET trước để lấy cookie, dùng làm Referer)
    endpoint: str         # đường dẫn AjaxPro
    ajax_method: str      # giá trị header X-AjaxPro-Method
    pick: int = 0         # số lượng số chính (kind="single")
    max_number: int = 0   # số lớn nhất hợp lệ (kind="single")
    has_bonus: bool = False  # có số phụ hay không (kind="single")
    kind: str = "single"  # "single" = một bộ số; "keno"/"bingo18" = bảng kết quả phân trang kiểu Keno; "max3d" = nhiều giải, mỗi giải nhiều số 3 chữ số
    game_id: str = ""     # trường "GameId" trong payload (kind="max3d")
    daily_max_pages: int = 5        # số trang tối đa khi crawl hằng ngày
    backfill_max_pages: int = 1000  # chốt chặn khi backfill
    delay: float = 1.5              # giây nghỉ giữa hai request
    send_check_multi: bool = True  # kind="max3d": payload có "CheckMulti" hay không
    ajax_key: str = ""    # trường "Key" trong payload AjaxPro (riêng từng game)
    array_rows: int = 5    # số mảng con của "ArrayNumbers" trong payload
    array_width: int = 18  # độ dài mỗi mảng con của "ArrayNumbers" trong payload
    max_bonus: int | None = None  # số phụ lớn nhất; None = dùng max_number

    @property
    def data_file(self) -> Path:
        return DATA_DIR / f"{self.key}.jsonl"


POWER655 = Game(
    key="power655",
    name="Power 6/55",
    page_url=f"{BASE_URL}/vi/trung-thuong/ket-qua-trung-thuong/winning-number-655",
    endpoint=(
        f"{BASE_URL}/ajaxpro/"
        "Vietlott.PlugIn.WebParts.Game655CompareWebPart,Vietlott.PlugIn.WebParts.ashx"
    ),
    ajax_method="ServerSideDrawResult",
    ajax_key="ba667b86",
    pick=6,
    max_number=55,
    has_bonus=True,
)

LOTTO535 = Game(
    key="lotto535",
    name="Lotto 5/35",
    page_url=f"{BASE_URL}/vi/trung-thuong/ket-qua-trung-thuong/winning-number-535",
    endpoint=(
        f"{BASE_URL}/ajaxpro/"
        "Vietlott.PlugIn.WebParts.Game535CompareWebPart,Vietlott.PlugIn.WebParts.ashx"
    ),
    ajax_method="ServerSideDrawResult",
    ajax_key="9a2a7e23",
    pick=5,
    max_number=35,
    has_bonus=True,   # "số đặc biệt" sau dấu |
    max_bonus=12,
    array_width=35,
)

MEGA645 = Game(
    key="mega645",
    name="Mega 6/45",
    page_url=f"{BASE_URL}/vi/trung-thuong/ket-qua-trung-thuong/winning-number-645",
    endpoint=(
        f"{BASE_URL}/ajaxpro/"
        "Vietlott.PlugIn.WebParts.Game645CompareWebPart,Vietlott.PlugIn.WebParts.ashx"
    ),
    ajax_method="ServerSideDrawResult",
    ajax_key="60f614aa",
    pick=6,
    max_number=45,
    has_bonus=False,
    array_rows=6,
)

MAX3D = Game(
    key="max3d",
    name="Max 3D",
    page_url=f"{BASE_URL}/vi/trung-thuong/ket-qua-trung-thuong/winning-number-max-3D",
    endpoint=(
        f"{BASE_URL}/ajaxpro/"
        "Vietlott.PlugIn.WebParts.GameMax3DCompareWebPart,Vietlott.PlugIn.WebParts.ashx"
    ),
    ajax_method="ServerSideDrawResult",
    kind="max3d",
    game_id="5",
)

MAX3DPRO = Game(
    key="max3dpro",
    name="Max 3D Pro",
    page_url=f"{BASE_URL}/vi/trung-thuong/ket-qua-trung-thuong/winning-number-max-3Dpro",
    endpoint=(
        f"{BASE_URL}/ajaxpro/"
        "Vietlott.PlugIn.WebParts.GameMax3DProCompareWebPart,Vietlott.PlugIn.WebParts.ashx"
    ),
    ajax_method="ServerSideDrawResult",
    kind="max3d",
    game_id="7",
    send_check_multi=False,
)

# Keno: 20 số/kỳ (1-80), ~119 kỳ/ngày, ~6 kỳ/trang -> cần nhiều trang mỗi ngày
KENO = Game(
    key="keno",
    name="Keno",
    page_url=f"{BASE_URL}/vi/trung-thuong/ket-qua-trung-thuong/winning-number-keno",
    endpoint=(
        f"{BASE_URL}/ajaxpro/"
        "Vietlott.PlugIn.WebParts.GameKenoCompareWebPart,Vietlott.PlugIn.WebParts.ashx"
    ),
    ajax_method="ServerSideDrawResult",
    kind="keno",
    game_id="6",
    pick=20,
    max_number=80,
    has_bonus=False,
    daily_max_pages=60,
    backfill_max_pages=20000,
    delay=0.8,
)

# Bingo18: 3 số 1-6 (như 3 viên xúc xắc, giữ nguyên thứ tự quay), ~144 kỳ/ngày, 6 kỳ/trang.
# Server chỉ giữ ~13.500 trang lịch sử (từ kỳ 0120546, 07/2025).
BINGO18 = Game(
    key="bingo18",
    name="Bingo18",
    page_url=f"{BASE_URL}/vi/trung-thuong/ket-qua-trung-thuong/winning-number-bingo18",
    endpoint=(
        f"{BASE_URL}/ajaxpro/"
        "Vietlott.PlugIn.WebParts.GameBingoCompareWebPart,Vietlott.PlugIn.WebParts.ashx"
    ),
    ajax_method="ServerSideDrawResult",
    kind="bingo18",
    game_id="8",
    pick=3,
    max_number=6,
    has_bonus=False,
    daily_max_pages=60,
    backfill_max_pages=20000,
    delay=3.0,  # nhanh hơn thì server trả 429
)

GAMES: dict[str, Game] = {
    g.key: g for g in (POWER655, LOTTO535, MEGA645, MAX3D, MAX3DPRO, KENO, BINGO18)
}

# Thứ tự giải của Max 3D và số lượng số 3 chữ số mỗi giải
MAX3D_PRIZES = (("special", 2), ("first", 4), ("second", 6), ("third", 8))
