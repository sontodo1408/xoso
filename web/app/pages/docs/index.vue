<script setup lang="ts">
usePageSeo({ title: () => tr('docs.title'), description: () => tr('seo.docs'), path: '/docs/' })
const cards = [
  { to: '/docs/schema', k: 'schema', c1: '#4d9fff', c2: '#6ee7ff', icon: '{ }' },
  { to: '/docs/python', k: 'python', c1: '#34d399', c2: '#bef264', icon: '</>' },
  { to: '/docs/faq', k: 'faq', c1: '#a78bfa', c2: '#f0abfc', icon: '?' },
]
</script>
<template>
  <main class="wrap page-pad">
    <Reveal><span class="eyebrow">{{ tr('docs.eyebrow') }}</span><h1 class="h2 big">{{ tr('docs.h1a') }}<span class="grad">{{ tr('docs.h1b') }}</span></h1><p class="lead">{{ tr('docs.lead') }}</p></Reveal>
    <div class="grid">
      <Reveal v-for="(c, i) in cards" :key="c.to" :delay="i * 80">
        <NuxtLink :to="c.to" class="card glass" :style="{ '--c1': c.c1, '--c2': c.c2 }">
          <span class="ic mono">{{ c.icon }}</span>
          <h3>{{ tr(`docs.card.${c.k}.t`) }}</h3>
          <p>{{ tr(`docs.card.${c.k}.p`) }}</p>
          <span class="go">{{ tr('docs.open') }} →</span>
        </NuxtLink>
      </Reveal>
    </div>
  </main>
</template>
<style scoped>
.page-pad { padding: 60px 0 90px; } .big { font-size: clamp(38px, 6vw, 68px); }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-top: 44px; }
.card { display: flex; flex-direction: column; gap: 10px; padding: 28px; height: 100%; transition: transform 0.45s var(--ease), border-color 0.3s, box-shadow 0.4s; }
.card:hover { transform: translateY(-8px); border-color: var(--c1); box-shadow: 0 24px 50px -24px var(--c1); }
.ic { width: 54px; height: 54px; display: grid; place-items: center; border-radius: 16px; font-weight: 700; font-size: 18px; color: #060714; background: linear-gradient(135deg, var(--c1), var(--c2)); }
h3 { font-size: 22px; margin-top: 8px; } p { color: var(--muted); flex: 1; }
.go { font-weight: 600; color: var(--c2t); transition: transform 0.3s var(--ease); } .card:hover .go { transform: translateX(6px); }
@media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }
</style>
