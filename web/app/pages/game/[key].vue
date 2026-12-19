<script setup lang="ts">
definePageMeta({ key: (r) => r.fullPath })
const route = useRoute()
const key = String(route.params.key)
const game = gameMeta(key)
if (!game) throw createError({ statusCode: 404, statusMessage: 'Không tìm thấy trò chơi', fatal: true })
const { data: d } = await useAsyncData(`game-${key}`, () => loadGame(key))
const accent = useState<{ c1: string; c2: string }>('accent')
accent.value = { c1: game.c1, c2: game.c2 }
const SITE = useRuntimeConfig().public.siteUrl as string
usePageSeo({
  title: () => tr('game.title', { n: game.name }),
  description: () => tr('seo.game', { name: game.name, n: fmt(d.value.totalDraws), a: fmtDate(d.value.firstDate), b: fmtDate(d.value.lastDate) }),
  path: `/game/${key}/`,
  jsonld: () => ({
    '@context': 'https://schema.org', '@type': 'Dataset', name: `${game.name} results`, url: `${SITE}/game/${key}/`,
    description: tr('seo.game', { name: game.name, n: d.value.totalDraws, a: d.value.firstDate, b: d.value.lastDate }),
    isAccessibleForFree: true, spatialCoverage: 'Vietnam', temporalCoverage: `${d.value.firstDate}/${d.value.lastDate}`, dateModified: d.value.lastDate,
    distribution: { '@type': 'DataDownload', encodingFormat: 'application/x-ndjson', contentUrl: `${SITE}/data/${key}.jsonl` },
  }),
})

const D = d.value
const latest = D.recent[0]
const idx = GAMES.findIndex((g) => g.key === key)
const prev = GAMES[(idx + GAMES.length - 1) % GAMES.length]!
const next = GAMES[(idx + 1) % GAMES.length]!

// ---------- single / keno ----------
const isNum = game.kind === 'single' || game.kind === 'keno'
const scope = ref<'all' | 'recent'>('all')
const pad = (n: number | string) => (typeof n === 'number' ? pad2(n) : n)
const heatItems = computed<HeatItem[]>(() => isNum
  ? D.numbers.map((x: any) => ({
      n: x.n, value: scope.value === 'all' ? x.freq : x.recent,
      tip: scope.value === 'all' ? tr('freq.tip.all', { n: pad2(x.n), v: x.freq, t: fmt(D.totalDraws) }) : tr('freq.tip.recent', { n: pad2(x.n), v: x.recent, t: D.window }),
    }))
  : [])
const selected = ref<number | string | null>(isNum ? [...D.numbers].sort((a: any, b: any) => b.freq - a.freq)[0].n : null)
const sel = computed(() => (isNum ? D.numbers.find((x: any) => x.n === selected.value) : null))
const expectedFreq = computed(() => (isNum ? (D.totalDraws * D.pick) / D.max : 0))
const bonusItems = computed<HeatItem[]>(() => (D.bonus ? D.bonus.map((x: any) => ({ n: x.n, value: x.freq, tip: tr('bonus.tip', { n: pad2(x.n), v: x.freq }) })) : []))
const hot = computed(() => (isNum ? [...D.numbers].sort((a: any, b: any) => b.recent - a.recent || b.freq - a.freq).slice(0, 10).map((x: any) => ({ label: pad2(x.n), value: x.recent, hot: true })) : []))
const cold = computed(() => (isNum ? [...D.numbers].sort((a: any, b: any) => a.recent - b.recent || a.freq - b.freq).slice(0, 10).map((x: any) => ({ label: pad2(x.n), value: x.recent })) : []))
const overdue = computed(() => (isNum
  ? [...D.numbers].sort((a: any, b: any) => b.drawsSince - a.drawsSince).slice(0, 12).map((x: any) => ({
      label: pad2(x.n), value: x.drawsSince,
      tip: tr('over.tip', { d: x.lastDate ? fmtDate(x.lastDate) : '—', days: x.daysSince ?? '—', gap: x.avgGap }),
    }))
  : []))
const sumBars = computed(() => (isNum ? D.sumHist.map((b: any) => ({ label: `${b.from}`, value: b.count, tip: tr('dist.sum.tip', { a: b.from, b: b.to, v: b.count }) })) : []))
const oddBars = computed(() => (isNum ? D.oddEven.map((v: number, k: number) => ({ label: `${k}${tr('dist.odd.l')}`, value: v, tip: tr('dist.odd.tip', { k, m: D.pick - k, v }) })) : []))
const hlBars = computed(() => (isNum ? D.highLow.map((v: number, k: number) => ({ label: `${k}${tr('dist.high.l')}`, value: v, tip: tr('dist.high.tip', { k, m: D.pick - k, v }) })) : []))

// ---------- bingo ----------
const th = D.theory
const sumBingo = computed(() => {
  if (game.kind !== 'bingo') return []
  const mx = Math.max(...D.sumCount.map((x: any) => x.count))
  return D.sumCount.map((x: any) => ({ label: String(x.s), value: x.count, expected: (th.sum[x.s] / th.total) * D.totalDraws, hot: x.count === mx, tip: tr('b.sum.tip', { s: x.s, v: x.count, e: ((th.sum[x.s] / th.total) * D.totalDraws).toFixed(0) }) }))
})
const clsSegs = computed(() => (game.kind === 'bingo'
  ? [{ label: tr('b.small'), value: D.cls.small, expected: 37.5, color: '#38bdf8' }, { label: tr('b.draw'), value: D.cls.draw, expected: 25, color: '#bef264' }, { label: tr('b.large'), value: D.cls.large, expected: 37.5, color: '#fb7185' }]
  : []))
const shapeSegs = computed(() => (game.kind === 'bingo'
  ? [{ label: tr('b.triple'), value: D.shape.triple, expected: (th.triple / 216) * 100, color: '#fbbf24' }, { label: tr('b.pair'), value: D.shape.pair, expected: (th.pair / 216) * 100, color: '#f472b6' }, { label: tr('b.diff'), value: D.shape.diff, expected: (th.diff / 216) * 100, color: '#818cf8' }]
  : []))
const faceBars = computed(() => (game.kind === 'bingo' ? D.face.map((v: number, i: number) => ({ label: String(i + 1), value: v, tip: tr('b.face.tip', { n: i + 1, v: fmt(v) }) })) : []))
const sinceBars = computed(() => (game.kind === 'bingo' ? [...D.sumCount].sort((a: any, b: any) => b.since - a.since).slice(0, 8).map((x: any) => ({ label: String(x.s), value: x.since })) : []))
const streakText = computed(() => (game.kind === 'bingo' ? tr(`b.cls.${D.streak.type}`) : ''))

// ---------- max3d ----------
const digitBars = (p: number) => (game.kind === 'max3d' ? D.digit[p].map((v: number, i: number) => ({ label: String(i), value: v, expected: D.totalNumbers / 10, tip: tr('m.digit.tip', { d: i, v: fmt(v) }) })) : [])
const tailItems = computed<HeatItem[]>(() => (game.kind === 'max3d' ? D.tail.map((v: number, i: number) => ({ n: String(i).padStart(2, '0'), value: v, tip: tr('m.tail.tip', { n: String(i).padStart(2, '0'), v }) })) : []))
const tailSel = ref<number | string | null>(null)

// ---------- bảng kỳ gần đây ----------
const q = ref('')
const limit = ref(12)
const rows = computed(() => {
  const s = q.value.trim().toLowerCase()
  return D.recent.filter((r: any) => !s || r.draw.includes(s) || fmtDate(r.date).includes(s) || r.date.includes(s))
})
const upper = (s: string) => s
const year = (iso: string) => iso.slice(0, 4)
</script>
<template>
  <main :style="{ '--c1': game.c1, '--c2': game.c2 }">
    <!-- HERO -->
    <section class="wrap hero">
      <NuxtLink to="/" class="back">{{ tr('game.back') }}</NuxtLink>
      <div class="head">
        <div>
          <span class="badge">{{ game.short }}</span>
          <h1 class="grad">{{ game.name }}</h1>
          <p class="lead">{{ gameText(game.key, 'rule') }}</p>
          <div class="chips">
            <span class="chip">{{ gameText(game.key, 'schedule') }}</span>
            <span class="chip">{{ fmtDate(D.firstDate) }} → {{ fmtDate(D.lastDate) }}</span>
            <span class="chip"><CountUp :to="D.totalDraws" /> {{ tr('game.draws') }}</span>
          </div>
        </div>
        <div class="latest glass">
          <small>{{ tr('game.latest', { n: latest.draw, d: fmtDate(latest.date) }) }}</small>
          <DrawView :game="game" :draw="latest" size="lg" :delay="300" />
          <div v-if="game.kind === 'bingo'" class="streak">{{ tr('game.streak') }}<b>{{ tr('game.streak.b', { n: D.streak.length, c: streakText }) }}</b>{{ tr('game.streak.t') }}</div>
        </div>
      </div>
      <div class="actions">
        <a class="btn primary" :href="`${useRuntimeConfig().app.baseURL}data/${key}.jsonl`.replace('//', '/')" download>{{ tr('game.download', { f: key + '.jsonl' }) }} <small class="mono">{{ fmtBytes(D.fileBytes) }}</small></a>
        <a class="btn ghost" :href="game.official" target="_blank" rel="noopener">{{ tr('game.official') }}</a>
      </div>
    </section>

    <!-- ============ SINGLE / KENO ============ -->
    <template v-if="isNum">
      <section class="section wrap">
        <Reveal>
          <span class="eyebrow">{{ tr('freq.eyebrow') }}</span>
          <h2 class="h2">{{ tr('freq.h2') }}</h2>
          <p class="lead">{{ tr('freq.lead') }}<b class="mono">{{ expectedFreq.toFixed(0) }}</b>{{ tr('freq.lead2') }}</p>
        </Reveal>
        <Reveal :delay="80">
          <div class="panel glass">
            <div class="ptop">
              <div class="seg2">
                <button :class="{ on: scope === 'all' }" @click="scope = 'all'">{{ tr('freq.all') }}</button>
                <button :class="{ on: scope === 'recent' }" @click="scope = 'recent'">{{ tr('freq.recent', { n: D.window }) }}</button>
                <i class="th" :style="{ transform: `translateX(${scope === 'all' ? 0 : 100}%)` }" />
              </div>
            </div>
            <div class="split">
              <NumberHeat :key="scope" v-model="selected" :items="heatItems" :cell="game.kind === 'keno' ? 52 : 58" />
              <aside v-if="sel" class="detail">
                <Transition name="swap" mode="out-in">
                  <div :key="sel.n" class="dwrap">
                    <Ball :n="sel.n" size="xl" :c1="game.c1" :c2="game.c2" still />
                    <dl>
                      <div><dt>{{ tr('sel.freq') }}</dt><dd><CountUp :key="sel.n" :to="sel.freq" :duration="700" />{{ tr('sel.times') }}</dd></div>
                      <div><dt>{{ tr('sel.rate') }}</dt><dd>{{ tr('sel.rate.v', { p: ((sel.freq / D.totalDraws) * 100).toFixed(1) }) }}</dd></div>
                      <div><dt>{{ tr('sel.gap') }}</dt><dd>{{ tr('sel.gap.v', { n: sel.avgGap }) }}</dd></div>
                      <div><dt>{{ tr('sel.absent') }}</dt><dd>{{ tr('sel.absent.v', { n: sel.drawsSince }) }}<template v-if="sel.daysSince != null">{{ tr('sel.absent.d', { n: sel.daysSince }) }}</template></dd></div>
                      <div><dt>{{ tr('sel.last') }}</dt><dd>{{ sel.lastDate ? fmtDate(sel.lastDate) : '—' }}</dd></div>
                    </dl>
                  </div>
                </Transition>
              </aside>
            </div>
          </div>
        </Reveal>
        <Reveal v-if="D.bonus" :delay="120">
          <div class="panel glass mt">
            <h3>{{ tr('bonus.h3', { n: D.bonusMax }) }}</h3>
            <NumberHeat :items="bonusItems" :cell="game.key === 'lotto535' ? 60 : 50" />
          </div>
        </Reveal>
      </section>

      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('hot.eyebrow') }}</span><h2 class="h2">{{ tr('hot.h2', { n: D.window }) }}</h2></Reveal>
        <div class="two">
          <Reveal :delay="0"><div class="panel glass"><h3>{{ tr('hot.h3') }}</h3><BarChart horizontal :items="hot" :unit="tr('unit.times')" /></div></Reveal>
          <Reveal :delay="120"><div class="panel glass"><h3>{{ tr('cold.h3') }}</h3><BarChart horizontal :items="cold" :unit="tr('unit.times')" /></div></Reveal>
        </div>
      </section>

      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('over.eyebrow') }}</span><h2 class="h2">{{ tr('over.h2') }}</h2><p class="lead">{{ tr('over.lead') }}</p></Reveal>
        <Reveal :delay="80"><div class="panel glass"><BarChart horizontal :items="overdue" :unit="tr('unit.draws')" /></div></Reveal>
      </section>

      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('dist.eyebrow') }}</span><h2 class="h2">{{ tr('dist.h2') }}</h2></Reveal>
        <div class="three">
          <Reveal :delay="0"><div class="panel glass"><h3>{{ tr('dist.sum') }}</h3><BarChart :items="sumBars" :height="170" /></div></Reveal>
          <Reveal :delay="100"><div class="panel glass"><h3>{{ tr('dist.odd') }}</h3><BarChart :items="oddBars" :height="170" /></div></Reveal>
          <Reveal :delay="200"><div class="panel glass"><h3>{{ tr('dist.high') }}</h3><BarChart :items="hlBars" :height="170" /></div></Reveal>
        </div>
        <Reveal :delay="100"><p class="fact">{{ tr('dist.consec', { p: (D.consecutiveRate * 100).toFixed(1) }) }}</p></Reveal>
      </section>

      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('pair.eyebrow') }}</span><h2 class="h2">{{ tr('pair.h2') }}</h2></Reveal>
        <div class="pairs">
          <Reveal v-for="(p, i) in D.pairs" :key="p.a + '-' + p.b" :delay="i * 50">
            <div class="pair glass"><Ball :n="p.a" size="sm" :c1="game.c1" :c2="game.c2" still /><Ball :n="p.b" size="sm" :c1="game.c2" :c2="game.c1" still /><b class="mono">×{{ p.count }}</b></div>
          </Reveal>
        </div>
      </section>
    </template>

    <!-- ============ BINGO18 ============ -->
    <template v-else-if="game.kind === 'bingo'">
      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('b.sum.eyebrow') }}</span><h2 class="h2">{{ tr('b.sum.h2') }}</h2><p class="lead">{{ tr('b.sum.lead') }}</p></Reveal>
        <Reveal :delay="80"><div class="panel glass"><BarChart :items="sumBingo" :height="260" /></div></Reveal>
      </section>
      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('b.ratio.eyebrow') }}</span><h2 class="h2">{{ tr('b.ratio.h2') }}</h2></Reveal>
        <div class="two">
          <Reveal><div class="panel glass"><h3>{{ tr('b.ratio.h3') }}</h3><Donut :segs="clsSegs" :size="190"><template #default="{ hover }"><b class="mono big">{{ hover ? hover.pct.toFixed(1) + '%' : fmt(D.totalDraws) }}</b><small>{{ hover ? hover.label : tr('b.donut.unit') }}</small></template></Donut></div></Reveal>
          <Reveal :delay="120"><div class="panel glass"><h3>{{ tr('b.shape.h3') }}</h3><Donut :segs="shapeSegs" :size="190"><template #default="{ hover }"><b class="mono big">{{ hover ? hover.pct.toFixed(1) + '%' : fmt(D.totalDraws) }}</b><small>{{ hover ? hover.label : tr('b.donut.unit') }}</small></template></Donut></div></Reveal>
        </div>
      </section>
      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('b.detail.eyebrow') }}</span><h2 class="h2">{{ tr('b.detail.h2') }}</h2></Reveal>
        <div class="three">
          <Reveal><div class="panel glass"><h3>{{ tr('b.face') }}</h3><BarChart :items="faceBars" :height="170" /></div></Reveal>
          <Reveal :delay="100"><div class="panel glass"><h3>{{ tr('b.since') }}</h3><BarChart horizontal :items="sinceBars" :unit="tr('unit.draws')" /></div></Reveal>
          <Reveal :delay="200"><div class="panel glass"><h3>{{ tr('b.spark') }}</h3><Spark :values="D.lastSums" :min="3" :max="18" :bands="[9.5, 11.5]" :height="190" /><p class="cap">{{ tr('b.spark.cap') }}</p></div></Reveal>
        </div>
      </section>
    </template>

    <!-- ============ MAX 3D ============ -->
    <template v-else>
      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('m.digit.eyebrow') }}</span><h2 class="h2">{{ tr('m.digit.h2') }}</h2><p class="lead">{{ tr('m.digit.lead', { n: fmt(D.totalNumbers) }) }}</p></Reveal>
        <div class="three">
          <Reveal v-for="(t, p) in [0, 1, 2]" :key="t" :delay="p * 100"><div class="panel glass"><h3>{{ tr('m.pos.' + p) }}</h3><BarChart :items="digitBars(p)" :height="170" /></div></Reveal>
        </div>
      </section>
      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('m.tail.eyebrow') }}</span><h2 class="h2">{{ tr('m.tail.h2') }}</h2></Reveal>
        <Reveal :delay="80"><div class="panel glass"><NumberHeat v-model="tailSel" :items="tailItems" :cols="10" /></div></Reveal>
      </section>
      <section class="section wrap">
        <Reveal><span class="eyebrow">{{ tr('m.rank.eyebrow') }}</span><h2 class="h2">{{ tr('m.rank.h2') }}</h2></Reveal>
        <div class="two">
          <Reveal><div class="panel glass"><h3>{{ tr('m.rank.all') }}</h3><div class="rank"><div v-for="(x, i) in D.topNums" :key="x.n" class="rk" :style="{ '--i': i }"><span class="pos mono">{{ i + 1 }}</span><Ball :n="x.n" pill size="sm" :c1="game.c1" :c2="game.c2" still /><b class="mono">×{{ x.count }}</b></div></div></div></Reveal>
          <Reveal :delay="120"><div class="panel glass"><h3>{{ tr('m.rank.special') }}</h3><div class="rank"><div v-for="(x, i) in D.topSpecial" :key="x.n" class="rk" :style="{ '--i': i }"><span class="pos mono">{{ i + 1 }}</span><Ball :n="x.n" pill size="sm" :c1="game.c2" :c2="game.c1" still /><b class="mono">×{{ x.count }}</b></div></div></div></Reveal>
        </div>
      </section>
    </template>

    <!-- GENERATOR -->
    <section class="section wrap narrow">
      <Reveal><span class="eyebrow">{{ tr('gen.eyebrow') }}</span><h2 class="h2">{{ tr('gen.h2') }}</h2></Reveal>
      <Reveal :delay="100"><Generator :game="game" :data="D" /></Reveal>
    </section>

    <!-- RECENT -->
    <section class="section wrap">
      <Reveal>
        <span class="eyebrow">{{ tr('hist.eyebrow') }}</span><h2 class="h2">{{ tr('hist.h2') }}</h2>
        <input v-model="q" class="search" type="search" :placeholder="tr('hist.search')">
      </Reveal>
      <Reveal :delay="80">
        <div class="panel glass tbl">
          <TransitionGroup name="row" tag="div" class="rows">
            <div v-for="(r, i) in rows.slice(0, limit)" :key="r.draw" class="tr" :style="{ '--i': i % 12 }">
              <div class="meta"><b class="mono">#{{ r.draw }}</b><small>{{ fmtDate(r.date) }}</small></div>
              <DrawView :game="game" :draw="r" size="sm" compact still />
            </div>
          </TransitionGroup>
          <p v-if="!rows.length" class="none">{{ tr('hist.none', { n: D.recent.length }) }}</p>
          <button v-if="rows.length > limit" class="btn ghost more" @click="limit += 12">{{ tr('hist.more', { n: rows.length - limit }) }}</button>
        </div>
      </Reveal>
    </section>

    <!-- NEXT / PREV -->
    <section class="wrap pager">
      <NuxtLink :to="`/game/${prev.key}`" class="pg glass" :style="{ '--c1': prev.c1, '--c2': prev.c2 }"><small>{{ tr('pager.prev') }}</small><b>{{ prev.name }}</b></NuxtLink>
      <NuxtLink :to="`/game/${next.key}`" class="pg glass r" :style="{ '--c1': next.c1, '--c2': next.c2 }"><small>{{ tr('pager.next') }}</small><b>{{ next.name }}</b></NuxtLink>
    </section>
  </main>
</template>
<style scoped>
.hero { padding-top: 28px; }
.back { display: inline-block; color: var(--muted); font-size: 14px; padding: 8px 0; transition: color 0.3s, transform 0.3s var(--ease); } .back:hover { color: var(--on); transform: translateX(-5px); }
.head { display: grid; grid-template-columns: 1.1fr 1fr; gap: 36px; align-items: center; margin: 18px 0 26px; }
.badge { font-family: var(--mono); font-weight: 600; font-size: 13px; padding: 5px 14px; border-radius: 99px; background: linear-gradient(110deg, var(--c1), var(--c2)); color: #060714; }
h1 { font-size: clamp(46px, 7vw, 96px); font-weight: 800; letter-spacing: -0.04em; line-height: 1; margin: 16px 0 14px; animation: titleIn 1s var(--ease) both; }
@keyframes titleIn { from { opacity: 0; transform: translateY(40px) scale(0.96); filter: blur(12px); } }
.chips { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; }
.latest { padding: 26px; display: grid; gap: 16px; animation: titleIn 1s 0.2s var(--ease) both; box-shadow: 0 30px 80px -40px var(--c1); }
.latest small { color: var(--muted); font-size: 13px; } .streak { font-size: 14px; color: var(--muted); } .streak b { color: var(--on); }
.actions { display: flex; gap: 14px; flex-wrap: wrap; } .actions small { opacity: 0.7; font-weight: 500; }
.panel { padding: 26px; } .panel h3 { font-size: 18px; margin-bottom: 18px; font-weight: 600; }
.mt { margin-top: 20px; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 34px; align-items: stretch; }
.three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-top: 34px; }
.two > *, .three > * { min-width: 0; } .two .panel, .three .panel { height: 100%; }
.section > .reveal + .reveal { margin-top: 34px; }
.ptop { margin-bottom: 22px; }
.seg2 { position: relative; display: inline-grid; grid-template-columns: 1fr 1fr; background: var(--inset); border: 1px solid var(--border); border-radius: 99px; padding: 4px; }
.seg2 button { position: relative; z-index: 1; padding: 9px 20px; border-radius: 99px; font-size: 14px; color: var(--muted); transition: color 0.3s; white-space: nowrap; } .seg2 button.on { color: var(--on); }
.th { position: absolute; top: 4px; bottom: 4px; left: 4px; width: calc((100% - 8px) / 2); border-radius: 99px; background: linear-gradient(110deg, var(--c1), var(--c2)); opacity: 0.55; transition: transform 0.5s var(--ease); }
.split { display: grid; grid-template-columns: 1fr 270px; gap: 28px; align-items: start; }
.detail { position: sticky; top: 96px; padding: 22px; border-radius: 20px; background: var(--inset); border: 1px solid var(--border); }
.dwrap { display: grid; gap: 18px; justify-items: center; } dl { width: 100%; margin: 0; display: grid; gap: 10px; } dl div { display: flex; justify-content: space-between; gap: 10px; font-size: 14px; } dt { color: var(--muted); } dd { margin: 0; font-weight: 600; text-align: right; }
.swap-enter-active, .swap-leave-active { transition: opacity 0.22s, transform 0.3s var(--ease); } .swap-enter-from { opacity: 0; transform: translateY(14px) scale(0.96); } .swap-leave-to { opacity: 0; transform: translateY(-10px); }
.fact { margin-top: 24px; color: var(--muted); } .fact b { color: var(--on); }
.pairs { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 30px; } .pair { display: flex; align-items: center; gap: 8px; padding: 12px 18px; border-radius: 99px; transition: transform 0.3s var(--ease); } .pair:hover { transform: translateY(-4px) scale(1.04); } .pair b { margin-left: 6px; color: var(--c2t); }
.cap { margin-top: 12px; font-size: 12px; color: var(--muted); }
.big { font-size: 26px; display: block; } .ring small, :deep(.mid small) { color: var(--muted); font-size: 12px; }
.rank { display: grid; gap: 10px; } .rk { display: flex; align-items: center; gap: 14px; opacity: 0; animation: rkIn 0.6s var(--ease) forwards; animation-delay: calc(var(--i) * 60ms); } .rk .pos { width: 24px; color: var(--muted); } .rk b { margin-left: auto; color: var(--c2t); }
@keyframes rkIn { from { opacity: 0; transform: translateX(-16px); } to { opacity: 1; transform: none; } }
.narrow { max-width: 860px; }
.search { margin-top: 16px; width: min(480px, 100%); padding: 14px 20px; border-radius: 99px; border: 1px solid var(--border); background: var(--surface); color: var(--text); font: inherit; outline: none; transition: border-color 0.3s, box-shadow 0.3s; } .search:focus { border-color: var(--c2); box-shadow: 0 0 0 4px color-mix(in srgb, var(--c2) 20%, transparent); }
.tbl { padding: 10px; } .rows { display: grid; }
.tr { display: grid; grid-template-columns: 150px 1fr; gap: 18px; align-items: center; padding: 14px 18px; border-radius: 16px; transition: background 0.3s; } .tr:hover { background: var(--surface-2); }
.meta { display: grid; } .meta small { color: var(--muted); }
.row-enter-active { transition: opacity 0.5s var(--ease), transform 0.5s var(--ease); transition-delay: calc(var(--i) * 40ms); } .row-enter-from { opacity: 0; transform: translateY(18px); } .row-leave-active { display: none; }
.none { padding: 30px; text-align: center; color: var(--muted); } .more { margin: 14px auto 8px; display: flex; }
.pager { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; padding-bottom: 70px; }
.pg { display: grid; gap: 4px; padding: 26px 30px; transition: transform 0.4s var(--ease), border-color 0.3s; } .pg.r { text-align: right; } .pg:hover { transform: translateY(-6px); border-color: var(--c1); } .pg small { color: var(--muted); } .pg b { font-size: 26px; background: linear-gradient(110deg, var(--g1), var(--g2)); -webkit-background-clip: text; background-clip: text; color: transparent; }
@media (max-width: 980px) { .head, .split, .two, .three { grid-template-columns: 1fr; } .detail { position: static; } .tr { grid-template-columns: 1fr; gap: 8px; } }
</style>
