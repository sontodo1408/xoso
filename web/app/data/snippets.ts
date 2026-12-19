// Các đoạn mã mẫu ở trang tài liệu. Đã chạy thử trên dữ liệu thật (tên trường: draw, date, numbers, bonus, prizes).
export const SNIPPETS: { id: string; lang: string; code: string }[] = [
  { id: '1', lang: 'pandas', code: `import pandas as pd

# dtype giữ nguyên số 0 ở đầu của mã kỳ
df = pd.read_json("power655.jsonl", lines=True, dtype={"draw": str})

main = df["numbers"].explode().value_counts().sort_index()   # 6 số chính
bonus = df["bonus"].value_counts().sort_index()               # số đặc biệt

print(main.sort_values(ascending=False).head(5))` },
  { id: '2', lang: 'Polars', code: `import polars as pl

b = pl.read_ndjson("bingo18.jsonl").with_columns(
    pl.col("numbers").list.sum().alias("total")
)
print(b.group_by("total").len().sort("total"))` },
  { id: '3', lang: 'DuckDB', code: `import duckdb

print(duckdb.sql("""
    SELECT list_sum(numbers) AS total, count(*) AS n
    FROM read_json_auto('bingo18.jsonl')
    GROUP BY 1 ORDER BY 1
"""))` },
  { id: '4', lang: 'Python', code: `import json
from collections import Counter

counter = Counter()
with open("keno.jsonl", encoding="utf-8") as f:
    for line in f:                       # mỗi lần chỉ giữ một dòng trong bộ nhớ
        counter.update(json.loads(line)["numbers"])

print(counter.most_common(5))` },
  { id: '5', lang: 'Python', code: `import json
from collections import Counter

positions = [Counter() for _ in range(3)]   # trăm, chục, đơn vị
with open("max3d.jsonl", encoding="utf-8") as f:
    for line in f:
        for tier in json.loads(line)["prizes"].values():
            for s in tier:
                for i, digit in enumerate(s):
                    positions[i][digit] += 1

for name, c in zip(["Hundreds", "Tens", "Units"], positions):
    print(name, c.most_common(3))` },
  { id: '6', lang: 'pandas', code: `import pandas as pd

for game in ["lotto535", "bingo18", "keno"]:
    df = pd.read_json(f"{game}.jsonl", lines=True, dtype={"draw": str})
    ids = df["draw"].astype(int)
    missing = sorted(set(range(ids.min(), ids.max() + 1)) - set(ids))
    print(game, "missing:", len(missing), missing[:5])` },
  { id: '7', lang: 'pandas + JavaScript', code: `# Python
import pandas as pd
url = "https://vietlott.sontd.io.vn/data/bingo18.jsonl"
df = pd.read_json(url, lines=True, dtype={"draw": str})

// JavaScript
const text = await (await fetch("https://vietlott.sontd.io.vn/data/mega645.jsonl")).text();
const draws = text.trim().split("\\n").map((line) => JSON.parse(line));
console.log(draws.at(-1));` },
]
