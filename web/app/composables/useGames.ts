export interface GameMeta {
  key: string
  name: string
  short: string
  kind: 'single' | 'keno' | 'bingo' | 'max3d'
  c1: string
  c2: string
  official: string
}

const OFFICIAL = 'https://vietlott.vn/vi/trung-thuong/ket-qua-trung-thuong/'

export const GAMES: GameMeta[] = [
  { key: 'power655', name: 'Power 6/55', short: '6/55', kind: 'single', c1: '#ff4d6d', c2: '#ff9e5a',
    official: OFFICIAL + '655' },
  { key: 'mega645', name: 'Mega 6/45', short: '6/45', kind: 'single', c1: '#4d9fff', c2: '#6ee7ff',
    official: OFFICIAL + '645' },
  { key: 'lotto535', name: 'Lotto 5/35', short: '5/35', kind: 'single', c1: '#a78bfa', c2: '#f0abfc',
    official: OFFICIAL + '535' },
  { key: 'keno', name: 'Keno', short: 'KENO', kind: 'keno', c1: '#34d399', c2: '#bef264',
    official: OFFICIAL + 'winning-number-keno' },
  { key: 'bingo18', name: 'Bingo18', short: 'B18', kind: 'bingo', c1: '#fbbf24', c2: '#fb923c',
    official: OFFICIAL + 'winning-number-bingo18' },
  { key: 'max3d', name: 'Max 3D', short: '3D', kind: 'max3d', c1: '#22d3ee', c2: '#818cf8',
    official: OFFICIAL + 'max-3d' },
  { key: 'max3dpro', name: 'Max 3D Pro', short: '3D PRO', kind: 'max3d', c1: '#f472b6', c2: '#fb7185',
    official: OFFICIAL + 'max-3dpro' },
]

export const gameMeta = (key: string) => GAMES.find((g) => g.key === key)

const files = import.meta.glob('../data/generated/*.json', { import: 'default' }) as Record<string, () => Promise<any>>

export async function loadGame(key: string): Promise<any> {
  const load = files[`../data/generated/${key}.json`]
  if (!load) throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy game', fatal: true })
  return load()
}

export async function loadSite(): Promise<any> {
  return files['../data/generated/_site.json']!()
}

export const fmt = (n: number) => new Intl.NumberFormat(lang.value === 'vi' ? 'vi-VN' : 'en-US').format(n)
export const fmtDate = (iso: string) => lang.value === 'vi'
  ? iso.split('-').reverse().join('/')
  : new Date(iso + 'T00:00:00Z').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC' })
export const fmtBytes = (b: number) => (b > 1e6 ? (b / 1e6).toFixed(1) + ' MB' : Math.round(b / 1e3) + ' KB')
export const pad2 = (n: number) => String(n).padStart(2, '0')
