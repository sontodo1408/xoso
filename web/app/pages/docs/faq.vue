<script setup lang="ts">
const site = useRuntimeConfig().public.siteUrl as string
const qa = computed(() => Array.from({ length: 7 }, (_, i) => ({ q: tr(`faq.q${i + 1}`), a: tr(`faq.a${i + 1}`) })))
const today = new Date().toISOString().slice(0, 10)
const citeText = computed(() => `Vietlott Lab (${new Date().getFullYear()}). Vietlott lottery results dataset [JSONL]. ${site}/. Accessed ${today}.`)
const citeBib = computed(() => `@misc{vietlottlab,\n  title        = {Vietlott Lab: Vietlott lottery results dataset},\n  year         = {${new Date().getFullYear()}},\n  howpublished = {\\url{${site}/}},\n  note         = {Accessed ${today}}\n}`)
usePageSeo({
  title: () => tr('faq.title'), description: () => tr('seo.faq'), path: '/docs/faq/',
  jsonld: () => ({
    '@context': 'https://schema.org', '@type': 'FAQPage',
    mainEntity: qa.value.map((x) => ({ '@type': 'Question', name: x.q, acceptedAnswer: { '@type': 'Answer', text: x.a } })),
  }),
})
const openIdx = ref(0)
</script>
<template>
  <main class="wrap page-pad">
    <Reveal><DocsNav /><span class="eyebrow">{{ tr('docs.eyebrow') }}</span><h1 class="h2 big">{{ tr('faq.h1a') }}<span class="grad">{{ tr('faq.h1b') }}</span></h1><p class="lead">{{ tr('faq.lead') }}</p></Reveal>
    <div class="list">
      <Reveal v-for="(x, i) in qa" :key="i" :delay="(i % 4) * 50">
        <div class="item glass" :class="{ on: openIdx === i }">
          <button class="q" :aria-expanded="openIdx === i" @click="openIdx = openIdx === i ? -1 : i">
            <span>{{ x.q }}</span><i class="pl" />
          </button>
          <div class="a"><div><p>{{ x.a }}</p></div></div>
        </div>
      </Reveal>
    </div>
    <Reveal><div class="glass cite">
      <h2>{{ tr('faq.cite.h') }}</h2><p>{{ tr('faq.cite.p') }}</p>
      <CodeBlock :code="citeText" :title="tr('faq.cite.text')" />
      <div class="gap" />
      <CodeBlock :code="citeBib" :title="tr('faq.cite.bib')" />
      <a class="btn" :href="REPO_URL" target="_blank" rel="noopener">{{ tr('faq.repo') }} ↗</a>
    </div></Reveal>
  </main>
</template>
<style scoped>
.page-pad { padding: 60px 0 90px; } .big { font-size: clamp(38px, 6vw, 68px); }
.list { display: grid; gap: 12px; margin-top: 40px; max-width: 860px; }
.item { overflow: hidden; transition: border-color 0.3s; } .item.on { border-color: var(--c1); }
.q { width: 100%; display: flex; justify-content: space-between; align-items: center; gap: 16px; text-align: left; padding: 20px 24px; font-size: 17px; font-weight: 600; }
.pl { position: relative; width: 18px; height: 18px; flex: none; }
.pl::before, .pl::after { content: ''; position: absolute; left: 0; right: 0; top: 8px; height: 2px; border-radius: 2px; background: var(--c2t); transition: transform 0.4s var(--ease); }
.pl::after { transform: rotate(90deg); } .item.on .pl::after { transform: rotate(0); }
.a { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.45s var(--ease); } .item.on .a { grid-template-rows: 1fr; }
.a > div { overflow: hidden; } .a p { padding: 0 24px 22px; color: var(--muted); }
.cite { margin-top: 44px; padding: 28px; max-width: 860px; } .cite h2 { margin-bottom: 6px; } .cite > p { color: var(--muted); margin-bottom: 16px; }
.gap { height: 12px; } .cite .btn { margin-top: 18px; }
</style>
