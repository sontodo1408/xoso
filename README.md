# Vietlott Lab

**Dữ liệu kết quả xổ số Vietlott ở dạng sạch, sẵn sàng phân tích, kèm một website thống kê trực quan.**

🌐 **Website:** https://vietlott.sontd.io.vn · 🇬🇧 [English summary](#english)

Vietlott Lab thu thập kết quả công khai của các trò chơi Vietlott, lưu toàn bộ lịch sử thành các file JSONL ngay trong repo này và hiển thị bằng một website tương tác: bản đồ nhiệt tần suất, theo dõi số vắng mặt, phân bố và trang thống kê riêng cho từng game.

## Vấn đề dự án giải quyết

Vietlott chỉ công bố kết quả dưới dạng trang web, mỗi trang chỉ vài kỳ. Điều đó gây khó khăn khi:

- muốn có **toàn bộ lịch sử** của một game trong một file máy đọc được;
- muốn giữ bộ dữ liệu **luôn mới** mà không phải tải lại từ đầu;
- muốn **nhìn thấy** quy luật (tần suất, số vắng mặt, phân bố tổng) mà chưa cần viết code;
- muốn **kiểm chứng** những lời đồn về số "nóng", số "lạnh" bằng dữ liệu thật.

Vietlott Lab giải quyết bằng: mỗi game một file JSONL, một crawler chỉ bổ sung kỳ mới, và một website giải thích các con số, kể cả việc nói rõ rằng quá khứ không thể dự đoán tương lai.

## Dữ liệu có gì

| Trò chơi | File | Ý nghĩa trường `numbers` |
|---|---|---|
| Power 6/55 | `data/power655.jsonl` | 6 số chính (kèm `bonus`) |
| Mega 6/45 | `data/mega645.jsonl` | 6 số |
| Lotto 5/35 | `data/lotto535.jsonl` | 5 số (kèm `bonus`) |
| Keno | `data/keno.jsonl` | 20 số từ 1–80 |
| Bingo18 | `data/bingo18.jsonl` | 3 mặt xúc xắc (1–6) |
| Max 3D | `data/max3d.jsonl` | `prizes` theo hạng giải (special/first/second/third) |
| Max 3D Pro | `data/max3dpro.jsonl` | `prizes` theo hạng giải |

Mỗi dòng là một kỳ quay:

```json
{"draw":"01438","date":"2026-12-17","numbers":[14,23,39,44,53,55],"bonus":24}
```

Mô tả đầy đủ từng trường, ví dụ Python / DuckDB / JavaScript, câu hỏi thường gặp và mẫu trích dẫn có tại trang [/docs](https://vietlott.sontd.io.vn/docs/).

### Dùng nhanh

```python
import pandas as pd

df = pd.read_json("https://vietlott.sontd.io.vn/data/power655.jsonl", lines=True, dtype={"draw": str})
print(df["numbers"].explode().value_counts().head())
```

## Tính năng website

- Trang riêng cho từng game: bản đồ nhiệt tần suất, số nóng / số vắng mặt, so sánh cửa sổ gần đây với toàn bộ lịch sử, phân bố tổng và chẵn/lẻ, giao diện xúc xắc Bingo18, bản đồ chữ số và đuôi số Max 3D
- **Tiếng Việt là ngôn ngữ chính**, có thêm English; giao diện sáng / tối
- Website tĩnh (không cần backend), tải nhanh; có SEO, sitemap và dữ liệu có cấu trúc JSON-LD
- Tải dữ liệu thô và tài liệu cho lập trình viên

## Cấu trúc repo

```
crawler/   Crawler Python cho vietlott.vn (chạy tiếp được, xử lý giới hạn tốc độ)
data/      Lịch sử dạng JSONL, mỗi game một file (được commit)
web/       Website tĩnh Nuxt 4 (đọc ../data lúc build)
scripts/   crawl-and-push.ps1 — crawl hằng ngày trên máy cá nhân, commit và push
.github/   Workflow build và deploy website lên GitHub Pages
```

## Cách hoạt động

1. **Crawl** — `crawler/` đọc kết quả công khai trên vietlott.vn và chỉ thêm các kỳ mới vào `data/*.jsonl`. Khi file đã có, nó dừng ngay khi gặp kỳ đã lưu; gặp lỗi HTTP 429 thì chờ rồi tiếp tục đúng trang đang dở.
2. **Đưa dữ liệu lên repo** — các dòng mới được commit vào `data/`.
3. **Build** — mỗi lần push có thay đổi trong `web/` hoặc `data/`, GitHub Actions chạy `nuxt generate` rồi deploy lên GitHub Pages.

> Vietlott chặn IP của máy chủ GitHub Actions (HTTP 403), nên bước crawl chạy trên máy cá nhân theo lịch hằng ngày (`scripts/crawl-and-push.ps1`); GitHub chỉ lo build và deploy.

## Tự chạy

**Crawler** (Python 3.13)

```bash
cd crawler
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.main                       # lấy kỳ mới nhất của mọi game
python -m src.main --game bingo18        # chỉ một game
python -m src.main --backfill            # chưa có file: lấy toàn bộ lịch sử; đã có file: chỉ bổ sung kỳ còn thiếu
```

**Website** (Node 22)

```bash
cd web
npm ci
npm run dev        # dựng thống kê từ ../data rồi chạy server phát triển
npm run generate   # sinh site tĩnh vào .output/public
```

## Lưu ý quan trọng

- Kết quả mỗi kỳ là sự kiện ngẫu nhiên độc lập. Tần suất và số "vắng mặt" chỉ mô tả quá khứ, **không thể dự đoán** kết quả tương lai. Hãy chơi có trách nhiệm.
- Lịch sử Keno và Bingo18 bắt đầu từ thời điểm vietlott.vn còn lưu trữ nên ngắn hơn các game khác.
- Đây là dự án thống kê độc lập, phi thương mại và **không liên kết với Vietlott**. Dữ liệu có nguồn từ kết quả công bố trên vietlott.vn.

## Trích dẫn

> Vietlott Lab (2026). *Bộ dữ liệu kết quả xổ số Vietlott* [JSONL]. https://vietlott.sontd.io.vn/

---

## English

**Vietlott Lab** collects the public draw results of all Vietlott games, stores the full history as JSONL files in this repository, and presents them on a visual statistics website (Vietnamese first, English available; light and dark themes).

- **Problem solved:** Vietlott only publishes a few draws per web page, so a complete, up-to-date, machine-readable history is hard to get. This project provides one JSONL file per game, an incremental crawler and a website that makes the numbers easy to explore.
- **Quick use:** download `https://vietlott.sontd.io.vn/data/<game>.jsonl` (e.g. `power655.jsonl`) or read the guide at [/docs](https://vietlott.sontd.io.vn/docs/).
- **Note:** every draw is an independent random event; statistics cannot predict future results. Independent, non-commercial project, not affiliated with Vietlott.
