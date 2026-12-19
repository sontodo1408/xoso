<script setup lang="ts">
import { SNIPPETS } from '~/data/snippets'
const site = useRuntimeConfig().public.siteUrl as string
const items = computed(() => SNIPPETS.map((s) => ({ ...s, code: s.code.replaceAll('https://vietlott.sontd.io.vn', site) })))
usePageSeo({ title: () => tr('py.title'), description: () => tr('seo.python'), path: '/docs/python/' })
</script>
<template>
  <main class="wrap page-pad">
    <Reveal><DocsNav /><span class="eyebrow">{{ tr('docs.eyebrow') }}</span><h1 class="h2 big">{{ tr('py.h1a') }}<span class="grad">{{ tr('py.h1b') }}</span></h1><p class="lead">{{ tr('py.lead') }}</p><p class="inst mono">{{ tr('py.install') }}</p></Reveal>
    <div class="list">
      <Reveal v-for="(s, i) in items" :key="s.id" :delay="60">
        <article class="ex">
          <h2><span class="num mono">{{ i + 1 }}</span>{{ tr(`py.${s.id}.t`) }}</h2>
          <p>{{ tr(`py.${s.id}.p`) }}</p>
          <CodeBlock :code="s.code" :title="s.lang" />
        </article>
      </Reveal>
    </div>
  </main>
</template>
<style scoped>
.page-pad { padding: 60px 0 90px; } .big { font-size: clamp(38px, 6vw, 68px); }
.inst { display: inline-block; margin-top: 16px; padding: 8px 16px; border-radius: 12px; background: var(--inset); border: 1px solid var(--border); font-size: 13px; color: var(--code); }
.list { display: grid; gap: 34px; margin-top: 44px; }
.ex h2 { font-size: 21px; display: flex; align-items: center; gap: 12px; }
.num { width: 32px; height: 32px; display: grid; place-items: center; border-radius: 10px; font-size: 14px; color: #060714; background: linear-gradient(135deg, var(--c1), var(--c2)); flex: none; }
.ex p { color: var(--muted); margin: 8px 0 14px 44px; }
@media (max-width: 700px) { .ex p { margin-left: 0; } }
</style>
