import { messages } from '~/i18n/messages'

export type Lang = 'vi' | 'en'
export type Theme = 'dark' | 'light'

// Trạng thái toàn cục. Server luôn render mặc định (vi/dark); client áp dụng lựa chọn đã lưu sau khi hydrate.
export const lang = ref<Lang>('vi')
export const theme = ref<Theme>('dark')
// true trong lúc đổi giao diện: tạm dừng nền động để việc vẽ lại nhẹ hơn
export const switching = ref(false)

export function tr(key: string, params?: Record<string, string | number>): string {
  const m = messages[lang.value][key] ?? messages.vi[key] ?? key
  return params ? m.replace(/\{(\w+)\}/g, (_, k) => String(params[k] ?? '')) : m
}

export function gameText(key: string, field: 'schedule' | 'tagline' | 'rule') {
  return tr(`g.${key}.${field}`)
}

export function initPrefs() {
  try {
    const l = localStorage.getItem('lang')
    lang.value = l === 'vi' || l === 'en' ? l : navigator.language.toLowerCase().startsWith('vi') ? 'vi' : 'en'
  } catch { /* storage bị chặn */ }
  theme.value = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark'
  document.documentElement.lang = lang.value
}

export function setLang(l: Lang) {
  lang.value = l
  document.documentElement.lang = l
  try { localStorage.setItem('lang', l) } catch {}
}

// Đổi giao diện sáng/tối; nếu trình duyệt hỗ trợ thì lan tròn từ vị trí nút bấm.
export function toggleTheme(origin?: { x: number; y: number }) {
  const next: Theme = theme.value === 'dark' ? 'light' : 'dark'
  const apply = () => {
    theme.value = next
    document.documentElement.dataset.theme = next
    try { localStorage.setItem('theme', next) } catch {}
  }
  const doc = document as any
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  if (!doc.startViewTransition || reduce || !origin) return apply()
  switching.value = true
  document.documentElement.classList.add('theme-switching')
  const r = Math.hypot(Math.max(origin.x, innerWidth - origin.x), Math.max(origin.y, innerHeight - origin.y))
  const vt = doc.startViewTransition(() => { apply(); return nextTick() })
  const done = () => { switching.value = false; document.documentElement.classList.remove('theme-switching') }
  vt.finished.then(done, done)
  vt.ready.then(() => {
    document.documentElement.animate(
      { clipPath: [`circle(0px at ${origin.x}px ${origin.y}px)`, `circle(${r}px at ${origin.x}px ${origin.y}px)`] },
      { duration: 600, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', pseudoElement: '::view-transition-new(root)' },
    )
  })
}
