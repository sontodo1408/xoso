<script setup lang="ts">
const { data: site } = await useAsyncData('site', () => loadSite())
const base = useRuntimeConfig().app.baseURL
const rows = computed(() => GAMES.map((g) => ({ g, s: site.value.games[g.key] })).filter((r) => r.s))

type Field = { name: string; type: string; desc: string }
const cfg: Record<string, { pick?: number; max?: number; bonus?: number }> = {
  power655: { pick: 6, max: 55, bonus: 55 },
  mega645: { pick: 6, max: 45 },
  lotto535: { pick: 5, max: 35, bonus: 12 },
}
function fields(key: string, kind: string): Field[] {
  const f: Field[] = [
    { name: 'draw', type: 'string', desc: tr('sf.draw') },
    { name: 'date', type: 'string', desc: tr('sf.date') },
  ]
  if (kind === 'single') {
    const c = cfg[key]!
    f.push({ name: 'numbers', type: 'number[' + c.pick + ']', desc: tr('sf.numbers.single', { pick: c.pick!, max: c.max! }) })
    if (c.bonus) f.push({ name: 'bonus', type: 'number', desc: tr('sf.bonus', { max: c.bonus }) })
  } else if (kind === 'keno') f.push({ name: 'numbers', type: 'number[20]', desc: tr('sf.numbers.keno') })
  else if (kind === 'bingo') f.push({ name: 'numbers', type: 'number[3]', desc: tr('sf.numbers.bingo') })
  else {
    f.push({ name: 'prizes', type: 'object', desc: tr('sf.prizes') })
    f.push({ name: 'prizes.*', type: 'string[]', desc: tr('sf.prizes.item') })
  }
  return f
}
const sample = (s: any) => JSON.stringify(s.latest[0])
usePageSeo({ title: () => tr('schema.title'), description: () => tr('seo.schema'), path: '/docs/schema/' })
</script>
<template>
  <main class="wrap page-pad">
    <Reveal><DocsNav /><span class="eyebrow">{{ tr('docs.eyebrow') }}</span><h1 class="h2 big">{{ tr('schema.h1a') }}<span class="grad">{{ tr('schema.h1b') }}</span></h1><p class="lead">{{ tr('schema.lead') }}</p></Reveal>

    <div class="list">
      <Reveal v-for="({ g, s }, i) in rows" :key="g.key" :delay="(i % 3) * 60">
        <section class="glass game" :style="{ '--c1': g.c1, '--c2': g.c2 }" :id="g.key">
          <header>
            <span class="badge">{{ g.short }}</span>
            <div><h2>{{ g.name }}</h2><small class="mono">{{ g.key }}.jsonl</small></div>
            <a class="btn primary" :href="`${base}data/${g.key}.jsonl`" download>{{ tr('schema.download') }}</a>
          </header>
          <dl class="meta">
            <div><dt>{{ tr('schema.rows') }}</dt><dd>{{ fmt(s.totalDraws) }}</dd></div>
            <div><dt>{{ tr('schema.range') }}</dt><dd>{{ fmtDate(s.firstDate) }} → {{ fmtDate(s.lastDate) }}</dd></div>
            <div><dt>{{ tr('schema.file') }}</dt><dd>{{ fmtBytes(s.fileBytes) }}</dd></div>
          </dl>
          <div class="tbl">
            <table>
              <thead><tr><th>{{ tr('schema.col.field') }}</th><th>{{ tr('schema.col.type') }}</th><th>{{ tr('schema.col.desc') }}</th></tr></thead>
              <tbody><tr v-for="f in fields(g.key, g.kind)" :key="f.name"><td class="mono nm">{{ f.name }}</td><td class="mono ty">{{ f.type }}</td><td>{{ f.desc }}</td></tr></tbody>
            </table>
          </div>
          <h3 class="sh">{{ tr('schema.sample') }}</h3>
          <CodeBlock :code="sample(s)" />
        </section>
      </Reveal>
    </div>

    <Reveal><div class="glass notes">
      <h2>{{ tr('schema.notes') }}</h2>
      <ul>
        <li>{{ tr('schema.note.1') }}</li><li>{{ tr('schema.note.2') }}</li><li>{{ tr('schema.note.3') }}</li>
        <li>{{ tr('schema.note.4') }}</li><li>{{ tr('schema.note.5') }}</li>
      </ul>
    </div></Reveal>
  </main>
</template>
<style scoped>
.page-pad { padding: 60px 0 90px; } .big { font-size: clamp(38px, 6vw, 68px); }
.list { display: grid; gap: 22px; margin-top: 40px; grid-template-columns: minmax(0, 1fr); } .list > *, .game { min-width: 0; }
.game { padding: 26px; transition: border-color 0.3s; } .game:hover { border-color: var(--c1); }
header { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
header > div { flex: 1; min-width: 160px; } h2 { font-size: 22px; } header small { color: var(--muted); }
.badge { font-family: var(--mono); font-weight: 600; font-size: 13px; padding: 8px 14px; border-radius: 12px; background: linear-gradient(110deg, var(--c1), var(--c2)); color: #060714; min-width: 70px; text-align: center; }
.meta { margin: 18px 0; display: flex; gap: 34px; flex-wrap: wrap; } dt { font-size: 12px; color: var(--muted); } dd { margin: 2px 0 0; font-weight: 600; }
.tbl { overflow-x: auto; border-radius: 14px; border: 1px solid var(--border); }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th { text-align: left; font-size: 12px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); padding: 10px 14px; background: var(--inset); }
td { padding: 11px 14px; border-top: 1px solid var(--border); vertical-align: top; }
.nm { color: var(--c2t); font-weight: 600; white-space: nowrap; } .ty { color: var(--muted); white-space: nowrap; }
.sh { margin: 22px 0 10px; font-size: 15px; color: var(--muted); font-weight: 600; }
.notes { margin-top: 40px; padding: 28px; } .notes h2 { margin-bottom: 12px; }
.notes ul { margin: 0; padding-left: 20px; display: grid; gap: 9px; color: var(--muted); }
@media (max-width: 700px) { .meta { gap: 18px; } }
</style>
