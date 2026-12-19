<script setup lang="ts">
export interface Seg { label: string; value: number; expected?: number; color: string }
const props = withDefaults(defineProps<{ segs: Seg[]; size?: number }>(), { size: 200 })
const R = 42, C = 2 * Math.PI * R
const total = computed(() => props.segs.reduce((a, s) => a + s.value, 0) || 1)
const arcs = computed(() => {
  let acc = 0
  return props.segs.map((s) => {
    const len = (s.value / total.value) * C
    const a = { ...s, len, off: -acc, pct: (s.value / total.value) * 100 }
    acc += len
    return a
  })
})
const el = ref<HTMLElement>()
const go = ref(false)
const hover = ref<number | null>(null)
onMounted(() => {
  const io = new IntersectionObserver(([e]) => { if (e!.isIntersecting) { go.value = true; io.disconnect() } }, { threshold: 0.3 })
  io.observe(el.value!)
  onBeforeUnmount(() => io.disconnect())
})
</script>
<template>
  <div ref="el" class="donut" :class="{ go }">
    <div class="ring" :style="{ width: size + 'px', height: size + 'px' }">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" :r="R" fill="none" stroke-width="10" class="trk" />
        <circle v-for="(a, i) in arcs" :key="a.label" cx="50" cy="50" :r="R" fill="none" :stroke="a.color" stroke-width="10" stroke-linecap="butt"
          :stroke-dasharray="go ? `${Math.max(a.len - 1.2, 0)} ${C}` : `0 ${C}`" :stroke-dashoffset="a.off"
          :class="{ dim: hover !== null && hover !== i }" :style="{ transitionDelay: i * 180 + 'ms' }"
          @mouseenter="hover = i" @mouseleave="hover = null" />
      </svg>
      <div class="mid"><slot :hover="hover !== null ? arcs[hover] : null" /></div>
    </div>
    <ul class="leg">
      <li v-for="(a, i) in arcs" :key="a.label" :class="{ on: hover === i }" @mouseenter="hover = i" @mouseleave="hover = null">
        <i :style="{ background: a.color }" /><b>{{ a.label }}</b>
        <span class="mono">{{ a.pct.toFixed(1) }}%</span>
        <small v-if="a.expected != null" class="mono">{{ tr('donut.exp', { p: a.expected.toFixed(1) }) }}</small>
      </li>
    </ul>
  </div>
</template>
<style scoped>
.donut { display: flex; align-items: center; gap: 28px; flex-wrap: wrap; justify-content: center; }
.ring { position: relative; }
.trk { stroke: var(--track); }
svg { width: 100%; height: 100%; transform: rotate(-90deg); overflow: visible; }
circle { transition: stroke-dasharray 1.4s var(--ease), opacity 0.3s, stroke-width 0.3s; cursor: pointer; }
circle.dim { opacity: 0.3; }
.mid { position: absolute; inset: 0; display: grid; place-content: center; text-align: center; pointer-events: none; }
.leg { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
.leg li { display: grid; grid-template-columns: 14px auto auto; gap: 4px 10px; align-items: center; padding: 8px 12px; border-radius: 12px; transition: background 0.3s; }
.leg li.on { background: var(--surface-2); }
.leg i { width: 12px; height: 12px; border-radius: 4px; }
.leg small { grid-column: 2 / -1; color: var(--muted); font-size: 12px; }
</style>
