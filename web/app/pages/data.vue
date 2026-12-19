<script setup lang="ts">
const { data: site } = await useAsyncData('site', () => loadSite())
const base = useRuntimeConfig().app.baseURL
const rows = computed(() => GAMES.map((g) => ({ g, s: site.value.games[g.key] })).filter((r) => r.s))
const SCHEMA = computed(() => ({
  single: { title: tr('data.single'), sample: '{"draw":"00001","date":"2017-08-01","numbers":[5,10,14,23,24,38],"bonus":35}', note: tr('data.single.n') },
  keno: { title: 'Keno', sample: '{"draw":"0269441","date":"2026-02-06","numbers":[7,11,16,19,21,22,27,29,35,36,45,51,52,53,54,55,56,67,71,80]}', note: tr('data.keno.n') },
  bingo: { title: 'Bingo18', sample: '{"draw":"0120546","date":"2025-07-27","numbers":[5,5,2]}', note: tr('data.bingo.n') },
  max3d: { title: 'Max 3D · Max 3D Pro', sample: '{"draw":"00001","date":"2019-04-22","prizes":{"special":["015","517"],"first":["334","279","576","060"],"second":["043","900","132","916","370","766"],"third":["634","573","539","048","967","262","523","185"]}}', note: tr('data.max3d.n') },
}))
const py = `import pandas as pd

df = pd.read_json("bingo18.jsonl", lines=True)
df["total"] = df["numbers"].apply(sum)
print(df["total"].value_counts().sort_index())`
const copied = ref('')
async function copy(text: string, id: string) {
  try { await navigator.clipboard.writeText(text); copied.value = id; setTimeout(() => (copied.value = ''), 1600) } catch {}
}
usePageSeo({ title: () => tr('data.title'), description: () => tr('seo.data'), path: '/data/' })
</script>
<template>
  <main class="wrap page-pad">
    <Reveal><span class="eyebrow">{{ tr('data.eyebrow') }}</span><h1 class="h2 big">{{ tr('data.h1a') }}<span class="grad">JSONL</span></h1><p class="lead">{{ tr('data.lead') }}</p></Reveal>

    <div class="list">
      <Reveal v-for="({ g, s }, i) in rows" :key="g.key" :delay="i * 60">
        <div class="item glass" :style="{ '--c1': g.c1, '--c2': g.c2 }">
          <span class="badge">{{ g.short }}</span>
          <div class="info"><h3>{{ g.name }}</h3><small class="mono">{{ g.key }}.jsonl</small></div>
          <dl>
            <div><dt>{{ tr('data.draws') }}</dt><dd><CountUp :to="s.totalDraws" /></dd></div>
            <div><dt>{{ tr('data.from') }}</dt><dd>{{ fmtDate(s.firstDate) }}</dd></div>
            <div><dt>{{ tr('data.to') }}</dt><dd>{{ fmtDate(s.lastDate) }}</dd></div>
            <div><dt>{{ tr('data.size') }}</dt><dd>{{ fmtBytes(s.fileBytes) }}</dd></div>
          </dl>
          <a class="btn primary" :href="`${base}data/${g.key}.jsonl`" download>{{ tr('data.dl') }}</a>
        </div>
      </Reveal>
    </div>

    <Reveal><h2 class="h2 sp">{{ tr('data.schema') }}</h2></Reveal>
    <div class="schemas">
      <Reveal v-for="(sc, k, i) in SCHEMA" :key="k" :delay="i * 80">
        <div class="glass code">
          <header><h3>{{ sc.title }}</h3><button class="cp" @click="copy(sc.sample, String(k))">{{ copied === k ? tr('data.copied') : tr('data.copy') }}</button></header>
          <pre class="mono">{{ sc.sample }}</pre>
          <p>{{ sc.note }}</p>
        </div>
      </Reveal>
    </div>

    <Reveal><h2 class="h2 sp">{{ tr('data.python') }}</h2></Reveal>
    <Reveal :delay="80"><div class="glass code"><header><h3>pandas</h3><button class="cp" @click="copy(py, 'py')">{{ copied === 'py' ? tr('data.copied') : tr('data.copy') }}</button></header><pre class="mono">{{ py }}</pre></div></Reveal>

    <Reveal><div class="glass about"><h3>{{ tr('data.src.h') }}</h3><p>{{ tr('data.src.p') }}</p></div></Reveal>
  </main>
</template>
<style scoped>
.page-pad { padding: 60px 0 90px; } .big { font-size: clamp(38px, 6vw, 68px); }
.list { display: grid; gap: 14px; margin-top: 40px; }
.item { display: grid; grid-template-columns: auto 1.1fr 2fr auto; gap: 24px; align-items: center; padding: 20px 26px; transition: transform 0.4s var(--ease), border-color 0.3s; }
.item:hover { transform: translateX(8px); border-color: var(--c1); }
.badge { font-family: var(--mono); font-weight: 600; font-size: 13px; padding: 8px 14px; border-radius: 12px; background: linear-gradient(110deg, var(--c1), var(--c2)); color: #060714; min-width: 70px; text-align: center; }
.info h3 { font-size: 20px; } .info small { color: var(--muted); }
dl { margin: 0; display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; } dt { font-size: 12px; color: var(--muted); } dd { margin: 2px 0 0; font-weight: 600; font-size: 15px; }
.sp { margin: 70px 0 28px; }
.schemas { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; } .schemas > * { min-width: 0; }
.code { padding: 22px; height: 100%; } .code header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
.code h3 { font-size: 17px; } .code p { margin-top: 12px; color: var(--muted); font-size: 14px; }
pre { margin: 0; padding: 16px; background: var(--inset); border-radius: 14px; overflow: auto; font-size: 12.5px; line-height: 1.6; color: var(--code); white-space: pre-wrap; word-break: break-all; }
.cp { padding: 6px 14px; border-radius: 99px; background: var(--surface-2); font-size: 13px; transition: background 0.3s, transform 0.3s var(--ease); } .cp:hover { background: var(--c1); transform: scale(1.06); }
.about { margin-top: 56px; padding: 28px; } .about p { color: var(--muted); margin-top: 8px; } code { background: var(--inset); padding: 2px 8px; border-radius: 6px; }
@media (max-width: 980px) { .item { grid-template-columns: 1fr; gap: 14px; } dl { grid-template-columns: repeat(2, 1fr); } .schemas { grid-template-columns: 1fr; } }
</style>
