<script setup lang="ts">
const el = ref<HTMLElement>()
let raf = 0
function move(e: PointerEvent) {
  const r = el.value!.getBoundingClientRect()
  const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height
  cancelAnimationFrame(raf)
  raf = requestAnimationFrame(() => {
    const s = el.value!.style
    s.setProperty('--rx', ((0.5 - y) * 12).toFixed(2) + 'deg')
    s.setProperty('--ry', ((x - 0.5) * 14).toFixed(2) + 'deg')
    s.setProperty('--mx', (x * 100).toFixed(1) + '%')
    s.setProperty('--my', (y * 100).toFixed(1) + '%')
  })
}
function leave() {
  const s = el.value!.style
  s.setProperty('--rx', '0deg'); s.setProperty('--ry', '0deg')
}
</script>
<template>
  <div ref="el" class="tilt" @pointermove="move" @pointerleave="leave"><div class="in"><slot /></div></div>
</template>
<style scoped>
.tilt { perspective: 900px; --rx: 0deg; --ry: 0deg; --mx: 50%; --my: 50%; height: 100%; }
.in {
  position: relative; height: 100%; transform: rotateX(var(--rx)) rotateY(var(--ry)); transform-style: preserve-3d; transition: transform 0.35s var(--ease);
  border-radius: var(--radius); overflow: hidden;
}
.in::before {
  content: ''; position: absolute; inset: 0; pointer-events: none; z-index: 2; opacity: 0; transition: opacity 0.4s;
  background: radial-gradient(420px circle at var(--mx) var(--my), var(--spot), transparent 45%);
}
.tilt:hover .in::before { opacity: 1; }
</style>
