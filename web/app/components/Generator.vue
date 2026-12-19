<script setup lang="ts">
const props = defineProps<{ game: GameMeta; data: any }>()
type Mode = 'random' | 'hot' | 'cold'
const mode = ref<Mode>('random')
const kenoCount = ref(6)
const slots = ref<(number | string)[]>([])
const bonus = ref<number | null>(null)
const rolling = ref(false)
const settled = ref(0)
const cv = ref<HTMLCanvasElement>()

const slotCount = computed(() => ({ single: props.data.pick, keno: kenoCount.value, bingo: 3, max3d: 3 }[props.game.kind]))
const hasMode = computed(() => props.game.kind === 'single' || props.game.kind === 'keno')
const rnd = (a: number, b: number) => a + Math.floor(Math.random() * (b - a + 1))

function pickNumbers(): number[] {
  const { max, numbers } = props.data
  const w = numbers.map((x: any) => (mode.value === 'hot' ? x.recent * x.recent + 1 : mode.value === 'cold' ? x.drawsSince + 1 : 1))
  const out: number[] = []
  const pool = numbers.map((x: any) => x.n)
  const ws = [...w]
  while (out.length < slotCount.value) {
    const sum = ws.reduce((a: number, b: number) => a + b, 0)
    let r = Math.random() * sum, i = 0
    for (; i < ws.length - 1 && r >= ws[i]; i++) r -= ws[i]
    out.push(pool[i]); pool.splice(i, 1); ws.splice(i, 1)
  }
  return out.sort((a, b) => a - b)
}
function final(): (number | string)[] {
  const k = props.game.kind
  if (k === 'single' || k === 'keno') return pickNumbers()
  if (k === 'bingo') return Array.from({ length: 3 }, () => rnd(1, 6))
  return Array.from({ length: 3 }, () => String(rnd(0, 999)).padStart(3, '0'))
}
const fake = (): number | string => {
  const k = props.game.kind
  if (k === 'bingo') return rnd(1, 6)
  if (k === 'max3d') return String(rnd(0, 999)).padStart(3, '0')
  return rnd(1, props.data.max)
}

let timers: any[] = []
function roll() {
  if (rolling.value) return
  timers.forEach(clearInterval); timers = []
  const res = final()
  const bn = props.game.kind === 'single' && props.data.bonusMax ? rnd(1, props.data.bonusMax) : null
  rolling.value = true; settled.value = 0; bonus.value = null
  slots.value = res.map(() => fake())
  const spin = setInterval(() => { slots.value = slots.value.map((v, i) => (i < settled.value ? v : fake())); if (bn !== null && settled.value < res.length + 1) bonus.value = rnd(1, props.data.bonusMax) }, 70)
  timers.push(spin)
  const total = res.length + (bn !== null ? 1 : 0)
  for (let i = 0; i < total; i++) {
    timers.push(setTimeout(() => {
      if (i < res.length) slots.value[i] = res[i]!; else bonus.value = bn
      settled.value = i + 1
      if (i === total - 1) { clearInterval(spin); rolling.value = false; confetti() }
    }, 650 + i * 380))
  }
}
function confetti() {
  const c = cv.value; if (!c) return
  const ctx = c.getContext('2d')!, w = (c.width = c.offsetWidth), h = (c.height = c.offsetHeight)
  const cols = [props.game.c1, props.game.c2, '#fff', '#fde68a']
  const ps = Array.from({ length: 90 }, () => ({ x: w / 2, y: h * 0.55, vx: (Math.random() - 0.5) * 13, vy: -Math.random() * 13 - 3, s: Math.random() * 7 + 3, r: Math.random() * 6, vr: (Math.random() - 0.5) * 0.4, c: cols[rnd(0, 3)]!, life: 1 }))
  const step = () => {
    ctx.clearRect(0, 0, w, h)
    let alive = false
    for (const p of ps) {
      p.vy += 0.32; p.x += p.vx; p.y += p.vy; p.r += p.vr; p.life -= 0.011
      if (p.life > 0) { alive = true; ctx.save(); ctx.globalAlpha = Math.max(p.life, 0); ctx.translate(p.x, p.y); ctx.rotate(p.r); ctx.fillStyle = p.c; ctx.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2); ctx.restore() }
    }
    if (alive) requestAnimationFrame(step); else ctx.clearRect(0, 0, w, h)
  }
  step()
}
onBeforeUnmount(() => timers.forEach((t) => { clearInterval(t); clearTimeout(t) }))
const hint = computed(() => tr('gen.hint.' + mode.value, { n: props.data.window }))
</script>
<template>
  <div class="gen glass">
    <canvas ref="cv" class="confetti" />
    <div class="top">
      <div v-if="hasMode" class="seg">
        <button v-for="m in (['random', 'hot', 'cold'] as Mode[])" :key="m" :class="{ on: mode === m }" @click="mode = m">
          {{ tr('gen.' + m) }}
        </button>
        <i class="thumb" :style="{ transform: `translateX(${['random', 'hot', 'cold'].indexOf(mode) * 100}%)` }" />
      </div>
      <label v-if="game.kind === 'keno'" class="k">{{ tr('gen.pick') }} <input v-model.number="kenoCount" type="range" min="1" max="10"> <b class="mono">{{ kenoCount }}</b> {{ tr('gen.nums') }}</label>
    </div>
    <div class="stage">
      <template v-if="slots.length">
        <template v-if="game.kind === 'bingo'"><Dice v-for="(n, i) in slots" :key="i" :n="n as number" :size="76" :c1="game.c1" :c2="game.c2" still :class="{ shake: rolling && i >= settled }" /></template>
        <template v-else-if="game.kind === 'max3d'"><Ball v-for="(n, i) in slots" :key="i" :n="n" pill size="lg" :c1="game.c1" :c2="game.c2" still :class="{ shake: rolling && i >= settled }" /></template>
        <template v-else>
          <Ball v-for="(n, i) in slots" :key="i" :n="n" size="lg" :c1="game.c1" :c2="game.c2" still :class="{ shake: rolling && i >= settled }" />
          <template v-if="bonus !== null"><span class="plus">+</span><Ball :n="bonus" bonus size="lg" :c1="game.c1" still :class="{ shake: rolling && settled < slots.length + 1 }" /></template>
        </template>
      </template>
      <p v-else class="empty">{{ tr('gen.empty') }}</p>
    </div>
    <button class="btn primary" :disabled="rolling" @click="roll">{{ rolling ? tr('gen.rolling') : slots.length ? tr('gen.again') : tr('gen.go') }}</button>
    <p class="note"><template v-if="hasMode">{{ hint }}. </template>{{ tr('gen.note') }}</p>
  </div>
</template>
<style scoped>
.gen { position: relative; padding: 30px; display: grid; gap: 22px; justify-items: center; text-align: center; overflow: hidden; }
.confetti { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 5; }
.top { display: flex; gap: 20px; flex-wrap: wrap; justify-content: center; align-items: center; }
.seg { position: relative; display: grid; grid-template-columns: repeat(3, 1fr); background: var(--inset); border: 1px solid var(--border); border-radius: 99px; padding: 4px; }
.seg button { position: relative; z-index: 1; padding: 9px 18px; border-radius: 99px; font-size: 14px; color: var(--muted); transition: color 0.3s; white-space: nowrap; }
.seg button.on { color: var(--on); }
.thumb { position: absolute; z-index: 0; top: 4px; bottom: 4px; left: 4px; width: calc((100% - 8px) / 3); border-radius: 99px; background: linear-gradient(110deg, var(--c1), var(--c2)); opacity: 0.55; transition: transform 0.5s var(--ease); }
.k { display: flex; align-items: center; gap: 10px; color: var(--muted); font-size: 14px; }
.k input { accent-color: var(--c2); }
.stage { display: flex; flex-wrap: wrap; gap: 14px; justify-content: center; align-items: center; min-height: 84px; }
.empty { color: var(--muted); }
.plus { font-size: 24px; color: var(--muted); }
.shake { animation: shake 0.14s linear infinite !important; }
@keyframes shake { 0% { transform: translate(0, 0) rotate(0); } 25% { transform: translate(-2px, 3px) rotate(-6deg); } 50% { transform: translate(2px, -3px) rotate(5deg); } 75% { transform: translate(-3px, -1px) rotate(-4deg); } 100% { transform: translate(0, 0); } }
.note { font-size: 13px; color: var(--muted); max-width: 520px; }
.btn:disabled { opacity: 0.6; pointer-events: none; }
@media (max-width: 560px) { .seg button { padding: 8px 10px; font-size: 13px; } }
</style>
