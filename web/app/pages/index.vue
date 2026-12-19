<script setup lang="ts">
import logo from '~/assets/logo.png'
const { data: site } = await useAsyncData('site', () => loadSite())
const games = computed(() => GAMES.map((g) => ({ ...g, s: site.value.games[g.key] })).filter((g) => g.s))
const totals = computed(() => {
  const gs = games.value.map((g) => g.s)
  return {
    draws: gs.reduce((a: number, g: any) => a + g.totalDraws, 0),
    games: gs.length,
    first: gs.map((g: any) => g.firstDate).sort()[0],
    last: gs.map((g: any) => g.lastDate).sort().at(-1),
    days: Math.round((Date.parse(gs.map((g: any) => g.lastDate).sort().at(-1) + 'T00:00:00Z') - Date.parse(gs.map((g: any) => g.firstDate).sort()[0] + 'T00:00:00Z')) / 86400000 / 365.25 * 10) / 10,
  }
})
const SITE = useRuntimeConfig().public.siteUrl as string
const heroWords = computed(() => tr('home.h1').split(' '))
const px = ref(0), py = ref(0)
function parallax(e: PointerEvent) { px.value = e.clientX / innerWidth - 0.5; py.value = e.clientY / innerHeight - 0.5 }
usePageSeo({
  title: () => tr('home.title'), description: () => tr('seo.home'), path: '/',
  jsonld: () => [
    { '@context': 'https://schema.org', '@type': 'WebSite', name: 'Vietlott Lab', url: SITE + '/', inLanguage: ['vi', 'en'] },
    {
      '@context': 'https://schema.org', '@type': 'Dataset',
      name: 'Vietlott lottery results dataset', url: SITE + '/',
      description: tr('seo.home'), isAccessibleForFree: true, inLanguage: ['vi', 'en'],
      spatialCoverage: 'Vietnam', temporalCoverage: `${totals.value.first}/${totals.value.last}`,
      dateModified: totals.value.last, sameAs: REPO_URL,
      keywords: ['Vietlott', 'xổ số', 'lottery', 'Power 6/55', 'Mega 6/45', 'Keno', 'Bingo18', 'Max 3D'],
      distribution: games.value.map((g: any) => ({ '@type': 'DataDownload', encodingFormat: 'application/x-ndjson', name: g.name, contentUrl: `${SITE}/data/${g.key}.jsonl` })),
    },
  ],
})
const featureHeat = Array.from({ length: 40 }, (_, i) => ({ i, t: Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6)) }))
const featureBars = [38, 62, 45, 80, 55, 94, 70, 48, 66, 30]
</script>
<template>
  <main @pointermove="parallax">
    <!-- HERO -->
    <section class="hero wrap">
      <div class="copy">
        <span class="chip live"><i class="pulse" />{{ tr('home.live', { d: fmtDate(totals.last) }) }}</span>
        <h1>
          <span v-for="(w, i) in heroWords" :key="w + i + lang" class="w" :style="{ '--i': i }">{{ w }}&nbsp;</span>
          <span class="w grad" :style="{ '--i': heroWords.length }">Vietlott</span>
        </h1>
        <p class="lead sub">{{ tr('home.sub', { n: totals.games }) }}</p>
        <div class="cta">
          <NuxtLink to="/game/power655" class="btn primary">{{ tr('home.cta1') }} <span>→</span></NuxtLink>
          <NuxtLink to="/data" class="btn ghost">{{ tr('home.cta2') }}</NuxtLink>
        </div>
        <div class="kpis">
          <div><b><CountUp :to="totals.draws" /></b><span>{{ tr('home.kpi.draws') }}</span></div>
          <div><b><CountUp :to="totals.games" /></b><span>{{ tr('home.kpi.games') }}</span></div>
          <div><b><CountUp :to="totals.days" :decimals="1" /></b><span>{{ tr('home.kpi.years') }}</span></div>
        </div>
      </div>
      <div class="orbit" :style="{ '--px': px, '--py': py }" aria-hidden="true">
        <div class="ring r1" /><div class="ring r2" />
        <div class="core"><img :src="logo" alt="Logo" /></div>
        <div class="fl f1"><Ball :n="7" size="xl" c1="#ff4d6d" c2="#ff9e5a" /></div>
        <div class="fl f2"><Ball :n="23" size="lg" c1="#4d9fff" c2="#6ee7ff" :delay="150" /></div>
        <div class="fl f3"><Ball :n="41" size="xl" c1="#a78bfa" c2="#f0abfc" :delay="300" /></div>
        <div class="fl f4"><Ball :n="55" size="md" c1="#34d399" c2="#bef264" :delay="450" /></div>
        <div class="fl f5"><Dice :n="5" :size="64" c1="#fbbf24" c2="#fb923c" :delay="600" /></div>
        <div class="fl f6"><Dice :n="3" :size="48" c1="#22d3ee" c2="#818cf8" :delay="750" /></div>
      </div>
    </section>

    <!-- MARQUEE -->
    <section class="marq" :aria-label="tr('home.marquee')">
      <div class="track">
        <div v-for="k in 2" :key="k" class="grp" :aria-hidden="k === 2">
          <NuxtLink v-for="g in games" :key="g.key + k" :to="`/game/${g.key}`" class="m glass" :style="{ '--c1': g.c1, '--c2': g.c2 }">
            <small>{{ g.name }} · #{{ g.s.latest[0].draw }}</small>
            <DrawView :game="g" :draw="g.s.latest[0]" size="xs" compact still />
          </NuxtLink>
        </div>
      </div>
    </section>

    <!-- GAMES -->
    <section class="section wrap">
      <Reveal><span class="eyebrow">{{ tr('home.games.eyebrow') }}</span><h2 class="h2">{{ tr('home.games.h2a') }}<span class="grad">{{ tr('home.games.h2b') }}</span></h2><p class="lead">{{ tr('home.games.lead') }}</p></Reveal>
      <div class="cards">
        <Reveal v-for="(g, i) in games" :key="g.key" :delay="(i % 3) * 90">
          <NuxtLink :to="`/game/${g.key}`" class="gc-link">
            <TiltCard>
              <article class="gc glass" :style="{ '--c1': g.c1, '--c2': g.c2 }">
                <div class="glow" />
                <header><span class="badge">{{ g.short }}</span><span class="sch">{{ gameText(g.key, 'schedule') }}</span></header>
                <h3>{{ g.name }}</h3>
                <p>{{ gameText(g.key, 'tagline') }}</p>
                <div class="last"><small>{{ tr('home.card.last', { d: fmtDate(g.s.lastDate) }) }}</small><DrawView :game="g" :draw="g.s.latest[0]" size="xs" compact still /></div>
                <footer><span><b class="mono">{{ fmt(g.s.totalDraws) }}</b> {{ tr('home.card.draws') }}</span><span class="go">{{ tr('home.card.view') }} <i>→</i></span></footer>
              </article>
            </TiltCard>
          </NuxtLink>
        </Reveal>
      </div>
    </section>

    <!-- FEATURES -->
    <section class="section wrap">
      <Reveal><span class="eyebrow">{{ tr('home.feat.eyebrow') }}</span><h2 class="h2">{{ tr('home.feat.h2a') }}<span class="grad">{{ tr('home.feat.h2b') }}</span></h2></Reveal>
      <div class="bento">
        <Reveal class="b b1" :delay="0"><div class="glass card">
          <div class="vis heatv"><i v-for="c in featureHeat" :key="c.i" :style="{ '--t': c.t, '--i': c.i }" /></div>
          <h3>{{ tr('home.feat.1.t') }}</h3><p>{{ tr('home.feat.1.p') }}</p>
        </div></Reveal>
        <Reveal class="b b2" :delay="100"><div class="glass card">
          <div class="vis barv"><i v-for="(h, i) in featureBars" :key="i" :style="{ '--h': h + '%', '--i': i }" /></div>
          <h3>{{ tr('home.feat.2.t') }}</h3><p>{{ tr('home.feat.2.p') }}</p>
        </div></Reveal>
        <Reveal class="b b3" :delay="200"><div class="glass card">
          <div class="vis dicev"><Dice :n="4" :size="46" still /><Dice :n="6" :size="46" still /><Dice :n="2" :size="46" still /></div>
          <h3>{{ tr('home.feat.3.t') }}</h3><p>{{ tr('home.feat.3.p') }}</p>
        </div></Reveal>
        <Reveal class="b b4" :delay="300"><div class="glass card">
          <div class="vis genv"><Ball :n="12" size="sm" still /><Ball :n="29" size="sm" still /><Ball :n="35" size="sm" still /><Ball :n="48" size="sm" bonus still /></div>
          <h3>{{ tr('home.feat.4.t') }}</h3><p>{{ tr('home.feat.4.p') }}</p>
        </div></Reveal>
      </div>
    </section>

    <!-- CTA -->
    <section class="section wrap">
      <Reveal>
        <div class="cta-band glass">
          <div><h2 class="h2">{{ tr('home.band.h2a') }}<span class="grad">{{ tr('home.band.h2b') }}</span></h2><p class="lead">{{ tr('home.band.lead') }}</p></div>
          <NuxtLink to="/data" class="btn primary">{{ tr('home.band.cta') }} <span>→</span></NuxtLink>
        </div>
      </Reveal>
    </section>
  </main>
</template>
<style scoped>
.hero { display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 30px; align-items: center; min-height: calc(100vh - 120px); padding: 40px 0 60px; }
.chip.live { color: var(--text); }
.pulse { width: 8px; height: 8px; border-radius: 50%; background: #34d399; box-shadow: 0 0 0 0 #34d399; animation: pulse 2s infinite; }
@keyframes pulse { 70% { box-shadow: 0 0 0 10px transparent; } 100% { box-shadow: 0 0 0 0 transparent; } }
h1 { font-size: clamp(42px, 6.4vw, 84px); font-weight: 800; letter-spacing: -0.035em; line-height: 1.02; margin: 22px 0 20px; }
.w { display: inline-block; opacity: 0; transform: translateY(40px) rotate(4deg); filter: blur(10px); animation: word 0.9s var(--ease) forwards; animation-delay: calc(0.15s + var(--i) * 0.09s); }
@keyframes word { to { opacity: 1; transform: none; filter: none; } }
.sub { opacity: 0; animation: fade 1s 0.9s var(--ease) forwards; }
.cta { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 32px; opacity: 0; animation: fade 1s 1.05s var(--ease) forwards; }
.kpis { display: flex; gap: 38px; margin-top: 44px; flex-wrap: wrap; opacity: 0; animation: fade 1s 1.2s var(--ease) forwards; }
.kpis b { display: block; font-size: 34px; font-weight: 700; } .kpis div > span { color: var(--muted); font-size: 14px; }
@keyframes fade { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: none; } }
.orbit { position: relative; aspect-ratio: 1; max-width: 520px; width: 100%; justify-self: center; }
.ring { position: absolute; inset: 8%; border-radius: 50%; border: 1px dashed rgba(180,190,255,0.25); animation: spin 40s linear infinite; }
.ring.r2 { inset: 22%; animation-duration: 28s; animation-direction: reverse; border-style: solid; border-color: rgba(180,190,255,0.12); }
@keyframes spin { to { transform: rotate(360deg); } }
.core img { width: 62%; height: 62%; object-fit: contain; filter: drop-shadow(0 8px 24px rgba(255,120,40,0.45)); }
.core { position: absolute; inset: 36%; border-radius: 50%; display: grid; place-items: center; font-size: 76px; font-weight: 800; background: radial-gradient(circle at 30% 25%, rgba(255,255,255,0.18), rgba(255,255,255,0.02)); border: 1px solid var(--border); box-shadow: 0 0 90px -10px var(--c1), inset 0 0 40px rgba(255,255,255,0.05); animation: breathe 5s ease-in-out infinite; }
@keyframes breathe { 50% { transform: scale(1.07); box-shadow: 0 0 120px 0 var(--c2), inset 0 0 40px rgba(255,255,255,0.05); } }
.fl { position: absolute; translate: calc(var(--px) * var(--k, 30) * 1px) calc(var(--py) * var(--k, 30) * 1px); transition: translate 0.5s var(--ease); }
.f1 { left: 6%; top: 14%; --k: 46; } .f2 { right: 10%; top: 6%; --k: -30; } .f3 { right: 0%; top: 46%; --k: 56; }
.f4 { left: 22%; bottom: 8%; --k: -50; } .f5 { left: 0%; top: 52%; --k: 36; } .f6 { right: 26%; bottom: 2%; --k: -24; }
.fl:nth-of-type(odd) { animation: bob 7s ease-in-out infinite alternate; } .fl:nth-of-type(even) { animation: bob 9s ease-in-out -3s infinite alternate-reverse; }
@keyframes bob { to { margin-top: -22px; transform: rotate(6deg); } }
.marq { overflow: hidden; border-block: 1px solid var(--border); background: var(--inset); padding: 18px 0; mask-image: linear-gradient(90deg, transparent, #000 8%, #000 92%, transparent); }
.track { display: flex; width: max-content; animation: marq 55s linear infinite; }
.marq:hover .track { animation-play-state: paused; }
.grp { display: flex; gap: 16px; padding-right: 16px; }
.m { display: grid; gap: 8px; padding: 14px 20px; border-radius: 18px; transition: transform 0.35s var(--ease), border-color 0.3s; min-width: max-content; }
.m:hover { transform: translateY(-4px); border-color: var(--c1); }
.m small { color: var(--muted); font-size: 12px; }
@keyframes marq { to { transform: translateX(-50%); } }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 22px; margin-top: 44px; }
.gc-link { display: block; height: 100%; }
.gc { position: relative; padding: 26px; height: 100%; display: flex; flex-direction: column; gap: 10px; overflow: hidden; transition: border-color 0.4s; }
.gc:hover { border-color: color-mix(in srgb, var(--c1) 70%, transparent); }
.glow { position: absolute; width: 260px; height: 260px; right: -90px; top: -90px; border-radius: 50%; background: radial-gradient(circle, var(--c1), transparent 68%); opacity: 0.35; transition: opacity 0.5s, transform 0.8s var(--ease); }
.gc:hover .glow { opacity: 0.7; transform: scale(1.3); }
.gc header { display: flex; justify-content: space-between; align-items: center; position: relative; }
.badge { font-family: var(--mono); font-weight: 600; font-size: 13px; padding: 5px 12px; border-radius: 99px; background: linear-gradient(110deg, var(--c1), var(--c2)); color: #060714; }
.sch { font-size: 13px; color: var(--muted); }
.gc h3 { font-size: 28px; font-weight: 700; position: relative; margin-top: 6px; } .gc p { color: var(--muted); position: relative; }
.last { margin-top: auto; padding-top: 16px; display: grid; gap: 8px; position: relative; } .last small { color: var(--muted); font-size: 12px; }
.gc footer { display: flex; justify-content: space-between; align-items: center; padding-top: 14px; border-top: 1px solid var(--border); color: var(--muted); font-size: 14px; position: relative; }
.gc footer b { color: var(--on); } .go { color: var(--on); font-weight: 600; } .go i { display: inline-block; font-style: normal; transition: transform 0.35s var(--ease); } .gc:hover .go i { transform: translateX(6px); }
.bento { display: grid; grid-template-columns: repeat(6, 1fr); gap: 20px; margin-top: 44px; }
.b1 { grid-column: span 3; } .b2 { grid-column: span 3; } .b3 { grid-column: span 2; } .b4 { grid-column: span 4; }
.card { padding: 28px; height: 100%; transition: transform 0.5s var(--ease), border-color 0.4s; } .card:hover { transform: translateY(-6px); border-color: var(--c2); }
.card h3 { font-size: 21px; margin: 18px 0 8px; } .card p { color: var(--muted); }
.vis { height: 130px; display: flex; align-items: flex-end; gap: 8px; }
.heatv { display: grid; grid-template-columns: repeat(10, 1fr); gap: 6px; align-items: stretch; }
.heatv i { border-radius: 7px; background: color-mix(in srgb, var(--c1) calc(var(--t) * 90%), var(--track)); animation: hv 3.6s ease-in-out infinite; animation-delay: calc(var(--i) * 90ms); }
@keyframes hv { 50% { transform: scale(0.8); opacity: 0.5; } }
.barv i { flex: 1; height: var(--h); border-radius: 8px 8px 3px 3px; background: linear-gradient(180deg, var(--c2), var(--c1)); transform-origin: bottom; animation: bv 2.8s ease-in-out infinite; animation-delay: calc(var(--i) * 120ms); }
@keyframes bv { 50% { transform: scaleY(0.55); } }
.dicev, .genv { align-items: center; justify-content: center; gap: 12px; }
.cta-band { display: flex; align-items: center; justify-content: space-between; gap: 30px; flex-wrap: wrap; padding: 48px; background: linear-gradient(135deg, color-mix(in srgb, var(--c1) 22%, transparent), color-mix(in srgb, var(--c2) 12%, transparent)); }
@media (max-width: 900px) {
  .hero { grid-template-columns: 1fr; min-height: 0; } .orbit { max-width: 380px; }
  .bento { grid-template-columns: 1fr; } .b1, .b2, .b3, .b4 { grid-column: auto; }
}
</style>
