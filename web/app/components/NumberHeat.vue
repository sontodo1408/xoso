<script setup lang="ts">
export interface HeatItem { n: number | string; value: number; tip?: string }
const props = withDefaults(defineProps<{ items: HeatItem[]; cols?: number; invert?: boolean; modelValue?: number | string | null; cell?: number }>(), { cell: 52 })
const emit = defineEmits<{ 'update:modelValue': [v: number | string] }>()
const stats = computed(() => {
  const vs = props.items.map((i) => i.value)
  const min = Math.min(...vs), max = Math.max(...vs)
  return { min, max, span: max - min || 1 }
})
const ratio = (v: number) => { const r = (v - stats.value.min) / stats.value.span; return props.invert ? 1 - r : r }
const el = ref<HTMLElement>()
const go = ref(false)
const tip = reactive({ show: false, x: 0, y: 0, text: '' })
function over(e: MouseEvent, it: HeatItem) {
  const r = el.value!.getBoundingClientRect()
  tip.x = e.clientX - r.left; tip.y = e.clientY - r.top; tip.text = it.tip || `${it.n}: ${it.value}`; tip.show = true
}
onMounted(() => {
  const io = new IntersectionObserver(([e]) => { if (e!.isIntersecting) { go.value = true; io.disconnect() } }, { threshold: 0.15 })
  io.observe(el.value!)
  onBeforeUnmount(() => io.disconnect())
})
</script>
<template>
  <div ref="el" class="heat" :class="{ go }" @mouseleave="tip.show = false">
    <div class="cells" :style="{ gridTemplateColumns: cols ? `repeat(${cols}, minmax(0, 1fr))` : `repeat(auto-fill, minmax(${cell}px, 1fr))` }">
      <button v-for="(it, i) in items" :key="it.n" class="cell" :class="{ sel: modelValue === it.n }"
        :style="{ '--t': ratio(it.value).toFixed(3), '--i': i }"
        @mouseenter="over($event, it)" @mousemove="over($event, it)" @click="emit('update:modelValue', it.n)">
        <span class="n">{{ typeof it.n === 'number' ? String(it.n).padStart(2, '0') : it.n }}</span>
        <span class="v">{{ it.value }}</span>
      </button>
    </div>
    <div class="tip" :class="{ on: tip.show }" :style="{ transform: `translate(${tip.x + 14}px, ${tip.y + 14}px)` }">{{ tip.text }}</div>
  </div>
</template>
<style scoped>
.heat { position: relative; }
.cells { display: grid; gap: 8px; }
.cell {
  --t: 0; position: relative; aspect-ratio: 1.1; border-radius: 14px; display: grid; place-content: center; gap: 0; text-align: center; overflow: hidden;
  background: color-mix(in srgb, var(--c1) calc(var(--t) * 78%), color-mix(in srgb, var(--c2) calc(var(--t) * 20%), var(--track)));
  border: 1px solid color-mix(in srgb, var(--c2) calc(var(--t) * 60%), var(--border));
  opacity: 0; transform: scale(0.4) rotate(-12deg);
  transition: transform 0.35s var(--ease), box-shadow 0.35s, border-color 0.3s;
}
.go .cell { animation: pop 0.7s var(--ease) both; animation-delay: calc(var(--i) * 14ms); }
.cell .n { font-family: var(--mono); font-weight: 600; font-size: 15px; }
.cell .v { font-size: 11px; opacity: 0.72; }
.cell:hover { transform: translateY(-4px) scale(1.12); z-index: 3; box-shadow: 0 14px 30px -10px var(--c1); }
.cell.sel { outline: 2px solid var(--on); outline-offset: 2px; }
@keyframes pop { from { opacity: 0; transform: scale(0.4) rotate(-12deg); } to { opacity: 1; transform: none; } }
.tip {
  position: absolute; left: 0; top: 0; pointer-events: none; z-index: 10; padding: 8px 12px; font-size: 13px; white-space: nowrap;
  background: var(--pop); color: var(--text); border: 1px solid var(--border); border-radius: 10px; opacity: 0; transition: opacity 0.2s;
}
.tip.on { opacity: 1; }
</style>
