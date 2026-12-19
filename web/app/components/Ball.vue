<script setup lang="ts">
const props = withDefaults(defineProps<{
  n: number | string; size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl'; c1?: string; c2?: string
  bonus?: boolean; delay?: number; pill?: boolean; muted?: boolean; still?: boolean
}>(), { size: 'md', delay: 0 })
</script>
<template>
  <span class="ball" :class="[size, { bonus, pill, muted, still }]"
    :style="{ '--b1': c1 || 'var(--c1)', '--b2': c2 || 'var(--c2)', '--bd': delay + 'ms' }">
    <span class="t">{{ typeof n === 'number' ? String(n).padStart(2, '0') : n }}</span>
  </span>
</template>
<style scoped>
.ball {
  --s: 46px; position: relative; display: inline-grid; place-items: center; width: var(--s); height: var(--s); border-radius: 50%;
  font-family: var(--mono); font-weight: 600; font-size: calc(var(--s) * 0.38); color: #fff; flex: none;
  background: radial-gradient(circle at 32% 24%, rgba(255,255,255,0.85) 0 7%, rgba(255,255,255,0.12) 22%, transparent 38%),
    radial-gradient(circle at 70% 85%, rgba(0,0,0,0.38), transparent 55%),
    linear-gradient(145deg, var(--b1), var(--b2));
  box-shadow: 0 calc(var(--s) * 0.18) calc(var(--s) * 0.4) calc(var(--s) * -0.12) var(--b1), inset 0 -3px 6px rgba(0,0,0,0.25);
  text-shadow: 0 1px 2px rgba(0,0,0,0.4);
  animation: drop 0.9s var(--ease) both; animation-delay: var(--bd);
  transition: transform 0.35s var(--ease), filter 0.35s;
}
.ball.still { animation: none; }
.ball.xs { --s: 28px; } .ball.sm { --s: 36px; } .ball.md { --s: 46px; } .ball.lg { --s: 56px; } .ball.xl { --s: 80px; }
.ball.pill { width: auto; min-width: var(--s); padding: 0 calc(var(--s) * 0.34); border-radius: 999px; letter-spacing: 0.08em; }
.ball.bonus { background: radial-gradient(circle at 32% 24%, rgba(255,255,255,0.9) 0 7%, rgba(255,255,255,0.2) 22%, transparent 38%), linear-gradient(145deg, #fff, #cfd3ff); color: #1a1c3a; text-shadow: none; box-shadow: 0 0 0 2px var(--b1), 0 8px 24px -8px var(--b1); }
.ball.muted { filter: saturate(0.2) brightness(0.7); }
.ball:hover { transform: translateY(-4px) scale(1.12) rotate(-6deg); }
@keyframes drop {
  0% { opacity: 0; transform: translateY(-70px) scale(0.5) rotate(-120deg); }
  55% { opacity: 1; transform: translateY(6px) scale(1.06) rotate(8deg); }
  75% { transform: translateY(-8px) scale(0.98); }
  100% { opacity: 1; transform: none; }
}
</style>
