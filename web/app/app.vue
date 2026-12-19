<script setup lang="ts">
onMounted(initPrefs)
useHead({ htmlAttrs: { lang: () => lang.value } })
const accent = useState<{ c1: string; c2: string }>('accent', () => ({ c1: '#7c5cff', c2: '#22d3ee' }))
const route = useRoute()
watch(() => route.path, (p) => { if (!p.startsWith('/game/')) accent.value = { c1: '#7c5cff', c2: '#22d3ee' } })
</script>
<template>
  <div class="root" :style="{ '--c1': accent.c1, '--c2': accent.c2 }">
    <BgCanvas />
    <AppHeader />
    <NuxtPage />
    <footer class="ft">
      <div class="wrap">
        <p>{{ tr('ft.pre') }}<a href="https://vietlott.vn" target="_blank" rel="noopener">vietlott.vn</a>{{ tr('ft.post') }}</p>
        <p><a :href="REPO_URL" target="_blank" rel="noopener">{{ tr('ft.repo') }} ↗</a></p>
        <p class="warn">{{ tr('ft.warn') }}</p>
      </div>
    </footer>
  </div>
</template>
<style>
.root { min-height: 100vh; display: flex; flex-direction: column; }
.root > main, .root > .page { flex: 1; }
.ft { border-top: 1px solid var(--border); padding: 34px 0 44px; color: var(--muted); font-size: 14px; text-align: center; background: var(--inset); }
.ft a { color: var(--c2t); } .ft .warn { margin-top: 8px; opacity: 0.8; }
</style>
