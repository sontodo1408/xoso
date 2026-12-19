<script setup lang="ts">
const props = withDefaults(defineProps<{ to: number; duration?: number; decimals?: number; suffix?: string }>(), { duration: 1800, decimals: 0, suffix: '' })
const show = ref(props.to)
const el = ref<HTMLElement>()
const format = (v: number) => new Intl.NumberFormat('vi-VN', { minimumFractionDigits: props.decimals, maximumFractionDigits: props.decimals }).format(v)
let raf = 0
function run() {
  const t0 = performance.now()
  const tick = (t: number) => {
    const p = Math.min(1, (t - t0) / props.duration)
    const e = 1 - Math.pow(1 - p, 4)
    show.value = props.to * e
    if (p < 1) raf = requestAnimationFrame(tick)
  }
  raf = requestAnimationFrame(tick)
}
onMounted(() => {
  show.value = 0
  const io = new IntersectionObserver(([e]) => { if (e!.isIntersecting) { run(); io.disconnect() } }, { threshold: 0.3 })
  io.observe(el.value!)
  onBeforeUnmount(() => { io.disconnect(); cancelAnimationFrame(raf) })
})
watch(() => props.to, run)
</script>
<template><span ref="el" class="mono">{{ format(show) }}{{ suffix }}</span></template>
