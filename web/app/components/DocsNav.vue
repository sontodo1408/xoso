<script setup lang="ts">
const route = useRoute()
const tabs = [
  { to: '/docs/schema', k: 'docs.tab.schema' },
  { to: '/docs/python', k: 'docs.tab.python' },
  { to: '/docs/faq', k: 'docs.tab.faq' },
  { to: '/data', k: 'docs.tab.data' },
]
</script>
<template>
  <nav class="dn" aria-label="Docs">
    <NuxtLink v-for="t in tabs" :key="t.to" :to="t.to" :class="{ on: route.path.replace(/\/$/, '') === t.to }">{{ tr(t.k) }}</NuxtLink>
  </nav>
</template>
<style scoped>
.dn { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 26px; padding: 5px; width: fit-content; max-width: 100%; border-radius: 99px; background: var(--inset); border: 1px solid var(--border); }
.dn a { padding: 8px 18px; border-radius: 99px; font-size: 14px; font-weight: 600; color: var(--muted); transition: color 0.3s, background 0.3s; }
.dn a:hover { color: var(--on); }
.dn a.on { color: #060714; background: linear-gradient(110deg, var(--c1), var(--c2)); box-shadow: 0 4px 14px -4px var(--c1); }
</style>
