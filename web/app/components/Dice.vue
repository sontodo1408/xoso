<script setup lang="ts">
const props = withDefaults(defineProps<{ n: number; size?: number; delay?: number; c1?: string; c2?: string; still?: boolean }>(), { size: 56, delay: 0 })
const PIPS: Record<number, number[]> = { 1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8] }
</script>
<template>
  <span class="dice" :class="{ still }" :style="{ '--s': size + 'px', '--d1': c1 || 'var(--c1)', '--d2': c2 || 'var(--c2)', '--dd': delay + 'ms' }">
    <i v-for="i in 9" :key="i" :class="{ on: PIPS[n]?.includes(i - 1) }" />
  </span>
</template>
<style scoped>
.dice {
  display: inline-grid; grid-template: repeat(3, 1fr) / repeat(3, 1fr); width: var(--s); height: var(--s); padding: calc(var(--s) * 0.14);
  border-radius: calc(var(--s) * 0.24); flex: none;
  background: linear-gradient(145deg, #ffffff, #d9dcf5); box-shadow: 0 10px 26px -10px var(--d1), inset 0 -4px 8px rgba(80,80,140,0.25), inset 0 2px 3px #fff;
  animation: roll 1s var(--ease) both; animation-delay: var(--dd); transition: transform 0.35s var(--ease);
}
.dice.still { animation: none; }
.dice:hover { transform: translateY(-5px) rotate(8deg) scale(1.08); }
.dice i { place-self: center; width: 62%; aspect-ratio: 1; border-radius: 50%; }
.dice i.on { background: radial-gradient(circle at 35% 30%, var(--d2), var(--d1) 70%); box-shadow: inset 0 -2px 3px rgba(0,0,0,0.3); animation: pip 0.5s var(--ease) both; animation-delay: calc(var(--dd) + 500ms); }
@keyframes roll { 0% { opacity: 0; transform: translateY(-60px) rotate(-300deg) scale(0.4); } 60% { opacity: 1; transform: translateY(5px) rotate(14deg) scale(1.05); } 100% { opacity: 1; transform: none; } }
@keyframes pip { from { transform: scale(0); } to { transform: scale(1); } }
</style>
