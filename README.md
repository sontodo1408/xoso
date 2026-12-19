# Vietlott Lab

**Open Vietlott lottery results as clean, analysis-ready data — with a fast, visual statistics website on top.**

🌐 **Live site:** https://vietlott.sontd.io.vn · 🇻🇳 [Tóm tắt tiếng Việt](#tiếng-việt)

Vietlott Lab collects the public draw results of all Vietlott games, stores the complete history as plain JSONL files in this repository, and presents them as an interactive website with frequency heatmaps, absence tracking, distributions and per-game dashboards.

## The problem it solves

Vietlott publishes results only as web pages, one page of a few draws at a time. That makes it hard to:

- get the **full history** of a game in one machine-readable file;
- keep a local dataset **up to date** without re-downloading everything;
- **see** patterns (frequency, absence, sum distribution) without writing code first;
- **verify** claims about "hot" and "cold" numbers against the real record.

Vietlott Lab turns that into: one JSONL file per game, an incremental crawler, and a website that explains the numbers — including honestly stating that past draws cannot predict future ones.

## What you get

| Game | File | Content of `numbers` |
|---|---|---|
| Power 6/55 | `data/power655.jsonl` | 6 main numbers (+ `bonus`) |
| Mega 6/45 | `data/mega645.jsonl` | 6 numbers |
| Lotto 5/35 | `data/lotto535.jsonl` | 5 numbers (+ `bonus`) |
| Keno | `data/keno.jsonl` | 20 numbers from 1–80 |
| Bingo18 | `data/bingo18.jsonl` | 3 dice values (1–6) |
| Max 3D | `data/max3d.jsonl` | `prizes` by tier (special/first/second/third) |
| Max 3D Pro | `data/max3dpro.jsonl` | `prizes` by tier |

Each line is one draw:

```json
{"draw":"01438","date":"2026-12-17","numbers":[14,23,39,44,53,55],"bonus":24}
```

Full field reference, Python / DuckDB / JavaScript examples, FAQ and citation text are on the site: [`/docs`](https://vietlott.sontd.io.vn/docs/).

### Quick start

```python
import pandas as pd

df = pd.read_json("https://vietlott.sontd.io.vn/data/power655.jsonl", lines=True, dtype={"draw": str})
print(df["numbers"].explode().value_counts().head())
```

## Website features

- Per-game dashboards: number-frequency heatmap, hot/absent numbers, recent window vs. all-time, sum and parity distributions, Bingo18 dice view, Max 3D digit and tail maps
- Vietnamese / English and light / dark themes
- Static site (no backend), fast and cacheable; SEO metadata, sitemap and JSON-LD dataset markup
- Raw data downloads and developer documentation

## Repository layout

```
crawler/   Python crawler for vietlott.vn (resumable, rate-limit aware)
data/      JSONL history, one file per game (committed)
web/       Nuxt 4 static website (reads ../data at build time)
scripts/   crawl-and-push.ps1 — daily local crawl + commit + push
.github/   Workflow that builds and deploys the site to GitHub Pages
```

## How it works

1. **Crawl** — `crawler/` reads the public results from vietlott.vn and appends only new draws to `data/*.jsonl`. With an existing file it stops as soon as it reaches a draw it already has; on HTTP 429 it waits and resumes from the same page.
2. **Publish data** — new rows are committed to `data/`.
3. **Build** — on every push touching `web/` or `data/`, GitHub Actions runs `nuxt generate` and deploys to GitHub Pages.

> Vietlott blocks GitHub-hosted runner IPs (HTTP 403), so the crawl runs on a personal machine on a daily schedule (`scripts/crawl-and-push.ps1`); only build and deploy run on GitHub.

## Run it yourself

**Crawler** (Python 3.13)

```bash
cd crawler
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.main                       # fetch the newest draws for every game
python -m src.main --game bingo18        # one game only
python -m src.main --backfill            # no file: full history; file exists: only fill what is missing
```

**Website** (Node 22)

```bash
cd web
npm ci
npm run dev        # build stats from ../data and start the dev server
npm run generate   # static site into .output/public
```

## Important notes

- Draw outcomes are independent random events. Frequencies and "absent" numbers describe the past only and **cannot predict** future draws. Please play responsibly.
- Keno and Bingo18 history starts from what vietlott.vn still archives, so it is shorter than other games.
- This is an independent, non-commercial statistics project and is **not affiliated with Vietlott**. Data originates from the results published on vietlott.vn.

## Citing

> Vietlott Lab (2026). *Vietlott lottery results dataset* [JSONL]. https://vietlott.sontd.io.vn/

---

## Tiếng Việt

**Vietlott Lab** thu thập kết quả xổ số Vietlott, lưu toàn bộ lịch sử dạng file JSONL ngay trong repo này và hiển thị bằng một website thống kê trực quan.

**Giải quyết vấn đề gì?** Vietlott chỉ công bố kết quả từng trang nhỏ, khó lấy trọn lịch sử, khó giữ dữ liệu luôn mới và khó nhìn ra quy luật nếu không viết code. Dự án cung cấp: (1) mỗi game một file JSONL đầy đủ, (2) crawler chỉ bổ sung kỳ mới, (3) website có bản đồ nhiệt tần suất, số vắng mặt, phân bố tổng… hỗ trợ tiếng Việt/English và sáng/tối.

**Dùng nhanh:** tải file tại `https://vietlott.sontd.io.vn/data/<game>.jsonl` (ví dụ `power655.jsonl`) hoặc xem hướng dẫn tại [/docs](https://vietlott.sontd.io.vn/docs/).

**Lưu ý:** kết quả mỗi kỳ là ngẫu nhiên độc lập, thống kê không thể dự đoán kết quả tương lai. Dự án phi thương mại, không liên kết với Vietlott.
