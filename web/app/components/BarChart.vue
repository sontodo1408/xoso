<script setup lang="ts">
export interface Bar { label: string; value: number; expected?: number; tip?: string; hot?: boolean }
const props = withDefaults(defineProps<{ items: Bar[]; height?: number; horizontal?: boolean; unit?: string }>(), { height: 220, unit: '' })
const max = computed(() => Math.max(...props.items.map((i) => Math.max(i.value, i.expected || 0)), 1))
const el = ref<HTMLElement>()
const go = ref(false)
onMounted(() => {
  const io = new IntersectionObserver(([e]) => { if (e!.isIntersecting) { go.value = true; io.disconnect() } }, { threshold: 0.2 })
  io.observe(el.value!)
  onBeforeUnmount(() => io.disconnect())
})
const dense = computed(() => props.items.length > 20)
const pct = (v: number) => ((v / max.value) * 100).toFixed(2)
</script>
<template>
  <div ref="el" class="bars" :class="{ go, h: horizontal, dense }" :style="{ '--h': height + 'px' }">
    <template v-if="!horizontal">
      <div v-for="(b, i) in items" :key="b.label" class="col" :style="{ '--i': i }" :title="b.tip">
        <span class="val">{{ b.value }}{{ unit }}</span>
        <div class="track">
          <div class="fill" :class="{ hot: b.hot }" :style="{ '--p': pct(b.value) + '%' }" />
          <i v-if="b.expected != null" class="exp" :style="{ bottom: pct(b.expected) + '%' }" />
        </div>
        <span class="lab">{{ dense && i % 2 ? '' : b.label }}</span>
      </div>
    </template>
    <template v-else>
      <div v-for="(b, i) in items" :key="b.label" class="row" :style="{ '--i': i }" :title="b.tip">
        <span class="lab">{{ b.label }}</span>
        <div class="track"><div class="fill" :class="{ hot: b.hot }" :style="{ '--p': pct(b.value) + '%' }" /></div>
        <span class="val">{{ b.value }}{{ unit }}</span>
      </div>
    </template>
  </div>
</template>
<style scoped>
.bars:not(.h) { display: flex; align-items: flex-end; gap: clamp(4px, 1vw, 12px); height: calc(var(--h) + 54px); }
.col { flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 6px; height: 100%; justify-content: flex-end; }
.col .track { position: relative; width: 100%; height: var(--h); display: flex; align-items: flex-end; }
.col .fill { width: 100%; height: var(--p); border-radius: 10px 10px 4px 4px; transform: scaleY(0); transform-origin: bottom; background: linear-gradient(180deg, var(--c2), var(--c1)); opacity: 0.85; transition: filter 0.3s; }
.go .col .fill { animation: up 1s var(--ease) both; animation-delay: calc(var(--i) * 45ms); }
.col:hover .fill { filter: brightness(1.35); }
.fill.hot { background: linear-gradient(180deg, #fff, var(--c2)); box-shadow: 0 0 24px -2px var(--c2); opacity: 1; }
.exp { position: absolute; left: -3px; right: -3px; height: 2px; background: var(--on); opacity: 0.75; border-radius: 2px; box-shadow: 0 0 8px color-mix(in srgb, var(--on) 60%, transparent); }
.dense .col .val { display: none; } .dense .col { gap: 8px; }
.col .val { font-family: var(--mono); font-size: 11px; color: var(--muted); }
.col .lab { font-size: 12px; color: var(--muted); font-family: var(--mono); }
.row { display: grid; grid-template-columns: 52px 1fr 64px; align-items: center; gap: 12px; padding: 5px 0; }
.row .track { height: 12px; border-radius: 99px; background: var(--track); overflow: hidden; }
.row .fill { height: 100%; width: var(--p); border-radius: 99px; background: linear-gradient(90deg, var(--c1), var(--c2)); transform: scaleX(0); transform-origin: left; }
.go .row .fill { animation: right 1.1s var(--ease) both; animation-delay: calc(var(--i) * 60ms); }
.row .lab { font-family: var(--mono); font-weight: 600; }
.row .val { font-family: var(--mono); font-size: 13px; color: var(--muted); text-align: right; }
@keyframes up { to { transform: scaleY(1); } }
@keyframes right { to { transform: scaleX(1); } }
</style>
<style>
[data-theme='light'] .bars .fill.hot { background: linear-gradient(180deg, var(--c1), var(--c2)); }
</style>
