<script setup lang="ts">
const props = withDefaults(defineProps<{ values: number[]; min: number; max: number; bands?: number[]; height?: number }>(), { height: 190 })
const W = 600
const pts = computed(() => props.values.map((v, i) => [(i / (props.values.length - 1)) * W, props.height - ((v - props.min) / (props.max - props.min)) * (props.height - 16) - 8] as [number, number]))
const d = computed(() => pts.value.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`).join(' '))
const area = computed(() => `${d.value} L${W},${props.height} L0,${props.height} Z`)
const y = (v: number) => props.height - ((v - props.min) / (props.max - props.min)) * (props.height - 16) - 8
const el = ref<HTMLElement>()
const go = ref(false)
onMounted(() => {
  const io = new IntersectionObserver(([e]) => { if (e!.isIntersecting) { go.value = true; io.disconnect() } }, { threshold: 0.2 })
  io.observe(el.value!)
  onBeforeUnmount(() => io.disconnect())
})
</script>
<template>
  <div ref="el" class="spark" :class="{ go }">
    <svg :viewBox="`0 0 ${W} ${height}`" preserveAspectRatio="none" :style="{ height: height + 'px' }">
      <defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--c1)" stop-opacity="0.45" /><stop offset="1" stop-color="var(--c1)" stop-opacity="0" /></linearGradient></defs>
      <line v-for="b in bands" :key="b" x1="0" :x2="W" :y1="y(b)" :y2="y(b)" stroke="currentColor" style="color: var(--band)" stroke-dasharray="4 6" vector-effect="non-scaling-stroke" />
      <path :d="area" fill="url(#sg)" class="area" />
      <path :d="d" fill="none" stroke="var(--c2)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" pathLength="1" class="line" vector-effect="non-scaling-stroke" />
    </svg>
  </div>
</template>
<style scoped>
svg { width: 100%; display: block; overflow: visible; }
.line { stroke-dasharray: 1; stroke-dashoffset: 1; filter: drop-shadow(0 0 6px var(--c2)); }
.area { opacity: 0; }
.go .line { animation: draw 2.2s var(--ease) forwards; } .go .area { animation: fadeIn 1.4s 0.9s forwards; }
@keyframes draw { to { stroke-dashoffset: 0; } } @keyframes fadeIn { to { opacity: 1; } }
</style>
