<script setup lang="ts">
const cv = ref<HTMLCanvasElement>()
onMounted(() => {
  let pc = '190,200,255', lc = '140,150,255'
  const readTheme = () => { const s = getComputedStyle(document.documentElement); pc = s.getPropertyValue('--particle').trim() || pc; lc = s.getPropertyValue('--link').trim() || lc }
  readTheme(); watch(theme, () => nextTick(readTheme))
  const c = cv.value!, ctx = c.getContext('2d')!
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  let w = 0, h = 0, dpr = Math.min(devicePixelRatio || 1, 2), raf = 0
  const mouse = { x: -999, y: -999 }
  type P = { x: number; y: number; vx: number; vy: number; r: number; a: number }
  let ps: P[] = []
  const resize = () => {
    w = innerWidth; h = innerHeight
    c.width = w * dpr; c.height = h * dpr; c.style.width = w + 'px'; c.style.height = h + 'px'
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    const n = Math.min(110, Math.floor((w * h) / 14000))
    ps = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - 0.5) * 0.25, vy: (Math.random() - 0.5) * 0.25, r: Math.random() * 1.6 + 0.4, a: Math.random() * 0.5 + 0.25 }))
  }
  const draw = () => {
    if (switching.value) { raf = requestAnimationFrame(draw); return }
    ctx.clearRect(0, 0, w, h)
    for (const p of ps) {
      const dx = p.x - mouse.x, dy = p.y - mouse.y, d2 = dx * dx + dy * dy
      if (d2 < 16000) { const f = (1 - d2 / 16000) * 1.2; p.vx += (dx / Math.sqrt(d2 + 1)) * f * 0.05; p.vy += (dy / Math.sqrt(d2 + 1)) * f * 0.05 }
      p.vx *= 0.985; p.vy *= 0.985
      p.x += p.vx + (Math.random() - 0.5) * 0.03; p.y += p.vy - 0.04
      if (p.x < -10) p.x = w + 10; if (p.x > w + 10) p.x = -10; if (p.y < -10) p.y = h + 10; if (p.y > h + 10) p.y = -10
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fillStyle = `rgba(${pc},${p.a})`; ctx.fill()
    }
    for (let i = 0; i < ps.length; i++) for (let j = i + 1; j < ps.length; j++) {
      const a = ps[i]!, b = ps[j]!, dx = a.x - b.x, dy = a.y - b.y, d = dx * dx + dy * dy
      if (d < 9000) { ctx.strokeStyle = `rgba(${lc},${(1 - d / 9000) * 0.16})`; ctx.lineWidth = 0.6; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke() }
    }
    raf = requestAnimationFrame(draw)
  }
  const mv = (e: PointerEvent) => { mouse.x = e.clientX; mouse.y = e.clientY }
  resize(); addEventListener('resize', resize); addEventListener('pointermove', mv, { passive: true })
  if (reduce) draw(), cancelAnimationFrame(raf); else draw()
  onBeforeUnmount(() => { cancelAnimationFrame(raf); removeEventListener('resize', resize); removeEventListener('pointermove', mv) })
})
</script>
<template>
  <div class="bg" aria-hidden="true">
    <i class="blob b1" /><i class="blob b2" /><i class="blob b3" />
    <div class="grid" />
    <canvas ref="cv" />
  </div>
</template>
<style scoped>
.bg { position: fixed; inset: 0; z-index: -1; overflow: hidden; background: radial-gradient(1200px 700px at 50% -10%, var(--bg-top), var(--bg) 70%); transition: background 0.5s; }
canvas { position: absolute; inset: 0; }
.blob { position: absolute; border-radius: 50%; opacity: var(--blob-o); will-change: transform; -webkit-mask-image: radial-gradient(circle closest-side, #000 0%, transparent 100%); mask-image: radial-gradient(circle closest-side, #000 0%, transparent 100%); }
.b1 { width: 520px; height: 520px; left: -8%; top: 4%; background: var(--c1); animation: f1 22s ease-in-out infinite alternate; transition: background 1.2s; }
.b2 { width: 600px; height: 600px; right: -12%; top: 28%; background: var(--c2); animation: f2 26s ease-in-out infinite alternate; transition: background 1.2s; opacity: calc(var(--blob-o) * 0.76); }
.b3 { width: 420px; height: 420px; left: 30%; bottom: -14%; background: #7c5cff; animation: f3 30s ease-in-out infinite alternate; opacity: calc(var(--blob-o) * 0.6); }
.grid { position: absolute; inset: 0; background-image: linear-gradient(var(--grid) 1px, transparent 1px), linear-gradient(90deg, var(--grid) 1px, transparent 1px); background-size: 60px 60px; mask-image: radial-gradient(ellipse at 50% 30%, #000, transparent 75%); }
@keyframes f1 { to { transform: translate(18vw, 22vh) scale(1.25); } }
@keyframes f2 { to { transform: translate(-22vw, -18vh) scale(0.85); } }
@keyframes f3 { to { transform: translate(-16vw, -12vh) scale(1.3); } }
</style>
