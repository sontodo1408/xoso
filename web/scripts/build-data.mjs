// Đọc ../data/*.jsonl -> thống kê JSON cho web (app/data/generated) + copy file thô (public/data)
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DATA = path.resolve(ROOT, '..', 'data')
const OUT = path.join(ROOT, 'app/data/generated')
const RAW = path.join(ROOT, 'public/data')
fs.mkdirSync(OUT, { recursive: true })
fs.mkdirSync(RAW, { recursive: true })

const GAMES = {
  power655: { kind: 'single', pick: 6, max: 55, bonusMax: 55, window: 100 },
  mega645: { kind: 'single', pick: 6, max: 45, window: 100 },
  lotto535: { kind: 'single', pick: 5, max: 35, bonusMax: 12, window: 100 },
  keno: { kind: 'keno', pick: 20, max: 80, window: 1000 },
  bingo18: { kind: 'bingo', window: 1000 },
  max3d: { kind: 'max3d', window: 100 },
  max3dpro: { kind: 'max3d', window: 100 },
}
const RECENT = 200
const dayNum = (iso) => Math.floor(Date.parse(iso + 'T00:00:00Z') / 86400000)
const top = (arr, n, key) => [...arr].sort((a, b) => b[key] - a[key]).slice(0, n)

function numberStats(draws, getNums, max, window, lastDate) {
  const N = draws.length
  const freq = Array(max + 1).fill(0)
  const recent = Array(max + 1).fill(0)
  const lastIdx = Array(max + 1).fill(-1)
  const lastDay = Array(max + 1).fill(null)
  draws.forEach((d, i) => {
    for (const n of getNums(d)) {
      freq[n]++
      if (i >= N - window) recent[n]++
      lastIdx[n] = i
      lastDay[n] = d.date
    }
  })
  const out = []
  for (let n = 1; n <= max; n++) {
    out.push({
      n,
      freq: freq[n],
      recent: recent[n],
      drawsSince: lastIdx[n] < 0 ? N : N - 1 - lastIdx[n],
      lastDate: lastDay[n],
      daysSince: lastDay[n] ? dayNum(lastDate) - dayNum(lastDay[n]) : null,
      avgGap: freq[n] ? +(N / freq[n]).toFixed(2) : null,
    })
  }
  return out
}

function histogram(values, binWidth) {
  const min = Math.min(...values), max = Math.max(...values)
  const start = Math.floor(min / binWidth) * binWidth
  const bins = []
  for (let f = start; f <= max; f += binWidth) bins.push({ from: f, to: f + binWidth - 1, count: 0 })
  for (const v of values) bins[Math.floor((v - start) / binWidth)].count++
  return bins
}

function countBy(values, size) {
  const a = Array(size + 1).fill(0)
  for (const v of values) a[v]++
  return a
}

function singleLike(cfg, draws, lastDate) {
  const { pick, max, window } = cfg
  const out = {
    pick, max, window,
    numbers: numberStats(draws, (d) => d.numbers, max, window, lastDate),
    sumHist: histogram(draws.map((d) => d.numbers.reduce((a, b) => a + b, 0)), cfg.kind === 'keno' ? 20 : 20),
    oddEven: countBy(draws.map((d) => d.numbers.filter((n) => n % 2).length), pick),
    highLow: countBy(draws.map((d) => d.numbers.filter((n) => n > max / 2).length), pick),
    consecutiveRate: +(draws.filter((d) => d.numbers.some((n, i) => i && n - d.numbers[i - 1] === 1)).length / draws.length).toFixed(4),
  }
  if (cfg.bonusMax) {
    out.bonusMax = cfg.bonusMax
    out.bonus = numberStats(draws, (d) => [d.bonus], cfg.bonusMax, window, lastDate)
  }
  // cặp số hay đi cùng
  const pairs = new Map()
  for (const d of draws) {
    const a = d.numbers
    for (let i = 0; i < a.length; i++)
      for (let j = i + 1; j < a.length; j++) {
        const k = a[i] * 100 + a[j]
        pairs.set(k, (pairs.get(k) || 0) + 1)
      }
  }
  out.pairs = [...pairs.entries()].sort((x, y) => y[1] - x[1]).slice(0, 12)
    .map(([k, count]) => ({ a: Math.floor(k / 100), b: k % 100, count }))
  return out
}

// tổ hợp lý thuyết của 3 viên xúc xắc
function bingoTheory() {
  const sum = Array(19).fill(0)
  let triple = 0, pair = 0, diff = 0
  for (let a = 1; a <= 6; a++) for (let b = 1; b <= 6; b++) for (let c = 1; c <= 6; c++) {
    sum[a + b + c]++
    const u = new Set([a, b, c]).size
    if (u === 1) triple++; else if (u === 2) pair++; else diff++
  }
  return { sum, triple, pair, diff, total: 216 }
}
const bingoClass = (s) => (s <= 9 ? 'small' : s <= 11 ? 'draw' : 'large')

function bingo(draws) {
  const th = bingoTheory()
  const sums = draws.map((d) => d.numbers[0] + d.numbers[1] + d.numbers[2])
  const sumCount = countBy(sums, 18)
  const face = Array(7).fill(0)
  draws.forEach((d) => d.numbers.forEach((n) => face[n]++))
  const cls = { small: 0, draw: 0, large: 0 }
  const shape = { triple: 0, pair: 0, diff: 0 }
  draws.forEach((d, i) => {
    cls[bingoClass(sums[i])]++
    const u = new Set(d.numbers).size
    shape[u === 1 ? 'triple' : u === 2 ? 'pair' : 'diff']++
  })
  // chuỗi hiện tại cùng loại lớn/nhỏ
  let streak = 1
  const lastCls = bingoClass(sums.at(-1))
  for (let i = sums.length - 2; i >= 0 && bingoClass(sums[i]) === lastCls; i--) streak++
  // số kỳ vắng mặt của từng tổng
  const sinceSum = {}
  for (let s = 3; s <= 18; s++) sinceSum[s] = draws.length - 1 - sums.lastIndexOf(s)
  // số kỳ mỗi ngày (30 ngày gần nhất)
  const perDay = new Map()
  for (const d of draws) perDay.set(d.date, (perDay.get(d.date) || 0) + 1)
  const days = [...perDay.entries()].slice(-30).map(([date, count]) => ({ date, count }))
  // tổng của 60 kỳ gần nhất (sparkline)
  return {
    theory: { sum: th.sum, triple: th.triple, pair: th.pair, diff: th.diff, total: th.total },
    sumCount: sumCount.slice(3).map((count, i) => ({ s: i + 3, count, since: sinceSum[i + 3] })),
    face: face.slice(1),
    cls, shape,
    streak: { type: lastCls, length: streak },
    days,
    lastSums: sums.slice(-60),
  }
}

function max3d(draws) {
  const all = []
  const byTier = { special: [], first: [], second: [], third: [] }
  for (const d of draws) for (const [t, arr] of Object.entries(d.prizes)) { all.push(...arr); byTier[t].push(...arr) }
  const digit = [0, 1, 2].map(() => Array(10).fill(0))
  const tail = Array(100).fill(0)
  const num = new Map()
  for (const s of all) {
    for (let p = 0; p < 3; p++) digit[p][+s[p]]++
    tail[+s.slice(1)]++
    num.set(s, (num.get(s) || 0) + 1)
  }
  const topNums = [...num.entries()].sort((a, b) => b[1] - a[1]).slice(0, 15).map(([n, count]) => ({ n, count }))
  const specials = new Map()
  for (const s of byTier.special) specials.set(s, (specials.get(s) || 0) + 1)
  return {
    totalNumbers: all.length,
    digit, tail, topNums,
    topSpecial: [...specials.entries()].sort((a, b) => b[1] - a[1]).slice(0, 10).map(([n, count]) => ({ n, count })),
  }
}

const site = { generatedAt: new Date().toISOString(), games: {} }

for (const [key, cfg] of Object.entries(GAMES)) {
  const file = path.join(DATA, key + '.jsonl')
  if (!fs.existsSync(file)) { console.warn('bỏ qua (chưa có file):', key); continue }
  const draws = fs.readFileSync(file, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l))
  const first = draws[0], last = draws.at(-1)
  const days = new Set(draws.map((d) => d.date)).size
  // số kỳ bị thiếu so với dải mã liên tục từ kỳ đầu đến kỳ cuối
  const ids = new Set(draws.map((d) => +d.draw))
  const missing = (+last.draw - +first.draw + 1) - ids.size
  const meta = {
    key, kind: cfg.kind,
    totalDraws: draws.length,
    firstDate: first.date, lastDate: last.date, lastDraw: last.draw,
    activeDays: days,
    fileBytes: fs.statSync(file).size,
    missing,
  }
  let extra = {}
  if (cfg.kind === 'single' || cfg.kind === 'keno') extra = singleLike(cfg, draws, last.date)
  else if (cfg.kind === 'bingo') extra = { window: cfg.window, ...bingo(draws) }
  else extra = { window: cfg.window, ...max3d(draws) }

  const recent = draws.slice(-RECENT).reverse()
  fs.writeFileSync(path.join(OUT, key + '.json'), JSON.stringify({ ...meta, ...extra, recent }))
  fs.copyFileSync(file, path.join(RAW, key + '.jsonl'))
  site.games[key] = { ...meta, latest: recent.slice(0, 3) }
  console.log(key.padEnd(9), String(draws.length).padStart(6), 'kỳ', first.date, '->', last.date)
}
fs.writeFileSync(path.join(OUT, '_site.json'), JSON.stringify(site))

// ---------- SEO: sitemap.xml, robots.txt, llms.txt ----------
const SITE = (process.env.SITE_URL || 'https://vietlott.sontd.io.vn').replace(/\/$/, '')
const PUB = path.join(ROOT, 'public')
const lastmod = Object.values(site.games).map((g) => g.lastDate).sort().at(-1)
const routes = ['/', ...Object.keys(site.games).map((k) => `/game/${k}/`), '/data/', '/docs/', '/docs/schema/', '/docs/python/', '/docs/faq/']
fs.writeFileSync(path.join(PUB, 'sitemap.xml'),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
  routes.map((r) => `  <url><loc>${SITE}${r}</loc><lastmod>${lastmod}</lastmod></url>`).join('\n') + '\n</urlset>\n')
fs.writeFileSync(path.join(PUB, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${SITE}/sitemap.xml\n`)

const NAMES = { power655: 'Power 6/55', mega645: 'Mega 6/45', lotto535: 'Lotto 5/35', keno: 'Keno', bingo18: 'Bingo18', max3d: 'Max 3D', max3dpro: 'Max 3D Pro' }
const llm = [
  '# Vietlott Lab',
  '',
  '> Open, daily-updated dataset of Vietlott (Vietnam) lottery draw results: ' + Object.keys(site.games).map((k) => NAMES[k]).join(', ') + '. Collected from the public results on vietlott.vn and stored as newline-delimited JSON (JSONL). Independent statistics project, not affiliated with Vietlott. Bộ dữ liệu mở kết quả xổ số Vietlott, cập nhật hằng ngày.',
  '',
  '## Scope & disclaimer',
  '- Historical frequencies describe past draws only. Every draw is an independent random event; the statistics cannot predict future results.',
  `- Latest data: ${lastmod}.`,
  '',
  '## Record format (one JSON object per line, UTF-8)',
  '- Common: `draw` (string ID, leading zeros kept), `date` (YYYY-MM-DD).',
  '- Power 6/55, Mega 6/45, Lotto 5/35: `numbers` (sorted main numbers); Power 6/55 and Lotto 5/35 also have `bonus` (special number).',
  '- Keno: `numbers` = 20 sorted numbers from 1-80.',
  '- Bingo18: `numbers` = 3 dice values 1-6 in drawn order (total is not stored; sum them).',
  '- Max 3D / Max 3D Pro: `prizes` = { special: 2, first: 4, second: 6, third: 8 } three-digit strings.',
  '',
  '## Data files',
  ...Object.entries(site.games).map(([k, g]) => `- [${NAMES[k]}](${SITE}/data/${k}.jsonl): ${g.totalDraws} draws, ${g.firstDate} to ${g.lastDate}`),
  '',
  '## Pages',
  `- [Home](${SITE}/): overview and statistics`,
  ...Object.keys(site.games).map((k) => `- [${NAMES[k]}](${SITE}/game/${k}/): frequencies, absence, distribution, recent draws`),
  `- [Download data](${SITE}/data/)`,
  `- [Documentation](${SITE}/docs/)`,
  `- [Data schema](${SITE}/docs/schema/)`,
  `- [Python & JavaScript examples](${SITE}/docs/python/)`,
  `- [FAQ & how to cite](${SITE}/docs/faq/)`,
  '',
]
fs.writeFileSync(path.join(PUB, 'llms.txt'), llm.join('\n'))
console.log('SEO: sitemap.xml, robots.txt, llms.txt ->', SITE)
