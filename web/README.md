# Vietlott Lab (web)

Nuxt 4 (SSG) — thống kê trực quan từ `../data/*.jsonl`.

```bash
npm install
npm run dev        # build dữ liệu rồi chạy dev server
npm run generate   # build dữ liệu + sinh site tĩnh vào .output/public
```

- `scripts/build-data.mjs`: đọc `../data/*.jsonl` -> `app/data/generated/*.json` (thống kê) và copy file thô vào `public/data/`.
  Hai thư mục này được sinh tự động (đã gitignore).
- Deploy GitHub Pages: đặt `NUXT_APP_BASE_URL=/<tên-repo>/` khi chạy `npm run generate`.
- Thêm game mới: thêm vào `GAMES` trong `scripts/build-data.mjs` và `app/composables/useGames.ts`.
