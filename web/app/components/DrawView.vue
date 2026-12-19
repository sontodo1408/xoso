<script setup lang="ts">
const props = withDefaults(defineProps<{ game: GameMeta; draw: any; size?: 'xs' | 'sm' | 'md' | 'lg'; delay?: number; compact?: boolean; still?: boolean }>(), { size: 'md', delay: 0 })
const TIERS = ['special', 'first', 'second', 'third']
const total = computed(() => (props.draw.numbers ? props.draw.numbers.reduce((a: number, b: number) => a + b, 0) : 0))
const cls = computed(() => (total.value <= 9 ? 'small' : total.value <= 11 ? 'draw' : 'large'))
const diceSize = computed(() => ({ xs: 30, sm: 38, md: 50, lg: 68 }[props.size]))
</script>
<template>
  <div class="draw" :class="game.kind">
    <template v-if="game.kind === 'single'">
      <Ball v-for="(n, i) in draw.numbers" :key="n" :n="n" :size="size" :c1="game.c1" :c2="game.c2" :delay="delay + i * 90" :still="still" />
      <template v-if="draw.bonus != null">
        <span class="plus">+</span>
        <Ball :n="draw.bonus" bonus :size="size" :c1="game.c1" :delay="delay + draw.numbers.length * 90" :still="still" />
      </template>
    </template>
    <template v-else-if="game.kind === 'keno'">
      <Ball v-for="(n, i) in draw.numbers" :key="n" :n="n" :size="size === 'md' ? 'sm' : size" :c1="game.c1" :c2="game.c2" :delay="delay + i * 35" :still="still" />
    </template>
    <template v-else-if="game.kind === 'bingo'">
      <Dice v-for="(n, i) in draw.numbers" :key="i" :n="n" :size="diceSize" :c1="game.c1" :c2="game.c2" :delay="delay + i * 140" :still="still" />
      <span class="eq">=</span>
      <b class="sum mono">{{ total }}</b>
      <span class="tag" :class="cls">{{ tr(`b.cls.${cls}`) }}</span>
    </template>
    <template v-else>
      <div v-for="k in TIERS.filter((k) => !compact || k === 'special')" :key="k" class="tier">
        <small>{{ tr(`tier.${k}`) }}</small>
        <div class="nums">
          <Ball v-for="(s, i) in draw.prizes[k]" :key="s + i" :n="s" pill :size="size === 'md' ? 'sm' : size" :c1="game.c1" :c2="game.c2" :delay="delay + i * 60" :still="still" />
        </div>
      </div>
    </template>
  </div>
</template>
<style scoped>
.draw { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
.draw.max3d { flex-direction: column; align-items: flex-start; gap: 10px; }
.plus, .eq { color: var(--muted); font-weight: 700; }
.sum { font-size: 26px; font-weight: 700; margin-left: 2px; }
.tag { padding: 4px 12px; border-radius: 99px; font-size: 12px; font-weight: 700; letter-spacing: 0.04em; }
.tag.large { background: rgba(251, 113, 133, 0.2); color: color-mix(in srgb, #fb7185 60%, var(--on)); }
.tag.small { background: rgba(56, 189, 248, 0.2); color: color-mix(in srgb, #38bdf8 55%, var(--on)); }
.tag.draw { background: rgba(163, 230, 53, 0.22); color: color-mix(in srgb, #84cc16 50%, var(--on)); }
.tier { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.tier small { width: 64px; color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0.06em; }
.nums { display: flex; flex-wrap: wrap; gap: 6px; }
</style>
