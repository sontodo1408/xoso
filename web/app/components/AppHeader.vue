<script setup lang="ts">
import logo from '~/assets/logo.png'
const route = useRoute()
const open = ref(false)
const menu = ref(false)
const progress = ref(0)
function onTheme(e: MouseEvent) { const r = (e.currentTarget as HTMLElement).getBoundingClientRect(); toggleTheme({ x: r.left + r.width / 2, y: r.top + r.height / 2 }) }
const scrolled = ref(false)
onMounted(() => {
  const on = () => {
    const h = document.documentElement
    progress.value = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)
    scrolled.value = h.scrollTop > 12
  }
  on(); addEventListener('scroll', on, { passive: true })
  onBeforeUnmount(() => removeEventListener('scroll', on))
})
watch(() => route.fullPath, () => { open.value = false; menu.value = false })
</script>
<template>
  <header class="hd" :class="{ scrolled }">
    <div class="bar" :style="{ transform: `scaleX(${progress})` }" />
    <div class="wrap in">
      <NuxtLink to="/" class="logo"><img :src="logo" class="mark" alt="" width="34" height="34"><b>Vietlott<em>Lab</em></b></NuxtLink>
      <nav class="nav" :class="{ on: menu }">
        <NuxtLink to="/" class="l">{{ tr('nav.overview') }}</NuxtLink>
        <div class="dd" @mouseenter="open = true" @mouseleave="open = false">
          <button class="l" :class="{ active: route.path.startsWith('/game') }" @click="open = !open">{{ tr('nav.games') }} <svg width="10" height="10" viewBox="0 0 10 10"><path d="M1 3l4 4 4-4" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" /></svg></button>
          <div class="pop glass" :class="{ on: open }">
            <NuxtLink v-for="(g, i) in GAMES" :key="g.key" :to="`/game/${g.key}`" class="it" :style="{ '--c1': g.c1, '--c2': g.c2, '--i': i }">
              <i class="dot" /><span><b>{{ g.name }}</b><small>{{ gameText(g.key, 'schedule') }}</small></span>
            </NuxtLink>
          </div>
        </div>
        <NuxtLink to="/data" class="l">{{ tr('nav.data') }}</NuxtLink>
        <NuxtLink to="/docs" class="l" :class="{ active: route.path.startsWith('/docs') }">{{ tr('nav.docs') }}</NuxtLink>
        <div class="tools">
          <div class="langsw" role="group" :aria-label="tr('nav.lang')">
            <button :class="{ on: lang === 'vi' }" @click="setLang('vi')">VI</button>
            <button :class="{ on: lang === 'en' }" @click="setLang('en')">EN</button>
            <i class="thumb" :style="{ transform: `translateX(${lang === 'vi' ? 0 : 100}%)` }" />
          </div>
          <a class="themebtn gh" :href="REPO_URL" target="_blank" rel="noopener" :aria-label="tr('nav.github')" :title="tr('nav.github')">
            <svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 .5A11.5 11.5 0 0 0 .5 12c0 5.08 3.29 9.39 7.86 10.91.58.1.79-.25.79-.56v-2c-3.2.7-3.87-1.54-3.87-1.54-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.74.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.28 1.18-3.09-.12-.29-.51-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.78 0c2.2-1.49 3.16-1.18 3.16-1.18.63 1.59.23 2.76.12 3.05.74.81 1.18 1.83 1.18 3.09 0 4.42-2.7 5.39-5.27 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12 11.5 11.5 0 0 0 12 .5z" /></svg>
          </a>
          <button class="themebtn" :class="theme" :aria-label="theme === 'dark' ? tr('nav.theme.light') : tr('nav.theme.dark')" :title="theme === 'dark' ? tr('nav.theme.light') : tr('nav.theme.dark')" @click="onTheme">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
              <g class="sun"><circle cx="12" cy="12" r="4.2" fill="currentColor" /><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6" /></g>
              <path class="moon" d="M20 14.2A8 8 0 0 1 9.8 4a8 8 0 1 0 10.2 10.2z" fill="currentColor" />
            </svg>
          </button>
        </div>
      </nav>
      <button class="burger" :class="{ on: menu }" :aria-label="tr('nav.menu')" @click="menu = !menu"><i /><i /></button>
    </div>
  </header>
</template>
<style scoped>
.hd { position: sticky; top: 0; z-index: 50; transition: background 0.4s, backdrop-filter 0.4s, border-color 0.4s; border-bottom: 1px solid transparent; }
.hd.scrolled { background: var(--hdr); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); border-color: var(--border); }
.bar { position: absolute; left: 0; right: 0; bottom: -1px; height: 2px; background: linear-gradient(90deg, var(--c1), var(--c2)); transform-origin: left; box-shadow: 0 0 14px var(--c2); }
.in { display: flex; align-items: center; justify-content: space-between; height: 72px; }
.logo { display: flex; align-items: center; gap: 12px; font-size: 20px; }
.logo em { font-style: normal; font-weight: 500; color: var(--c2t); margin-left: 3px; }
.mark { width: 34px; height: 34px; object-fit: contain; transition: transform 0.6s var(--ease), filter 0.4s; filter: drop-shadow(0 4px 10px rgba(255,120,40,0.35)); }
.logo:hover .mark { transform: rotate(180deg) scale(1.1); }
.nav { display: flex; align-items: center; gap: 6px; }
.l { position: relative; display: inline-flex; align-items: center; gap: 7px; padding: 10px 16px; border-radius: 99px; color: var(--muted); font-weight: 500; font-size: 15px; transition: color 0.3s, background 0.3s; }
.l:hover, .l.router-link-exact-active, .l.active { color: var(--on); background: var(--surface-2); }
.dd { position: relative; }
.pop { position: absolute; right: -40px; top: calc(100% + 6px); width: 340px; padding: 10px; display: grid; grid-template-columns: 1fr 1fr; gap: 4px; opacity: 0; transform: translateY(14px) scale(0.96); pointer-events: none; transition: opacity 0.3s, transform 0.4s var(--ease); background: var(--pop); }
.pop.on { opacity: 1; transform: none; pointer-events: auto; }
.it { display: flex; align-items: center; gap: 10px; padding: 10px 12px; border-radius: 14px; transition: background 0.25s, transform 0.3s var(--ease); opacity: 0; transform: translateX(-8px); }
.pop.on .it { animation: itIn 0.45s var(--ease) both; animation-delay: calc(var(--i) * 40ms); }
@keyframes itIn { to { opacity: 1; transform: none; } }
.it:hover { background: var(--surface-2); transform: translateX(4px); }
.dot { width: 12px; height: 12px; border-radius: 50%; background: linear-gradient(135deg, var(--c1), var(--c2)); box-shadow: 0 0 12px var(--c1); flex: none; }
.it span { display: grid; line-height: 1.25; } .it b { font-size: 14px; font-weight: 600; } .it small { font-size: 11px; color: var(--muted); }
.burger { display: none; width: 44px; height: 44px; position: relative; border-radius: 12px; background: var(--surface); border: 1px solid var(--border); }
.burger i { position: absolute; left: 12px; right: 12px; height: 2px; background: var(--on); border-radius: 2px; transition: transform 0.4s var(--ease); }
.burger i:first-child { top: 16px; } .burger i:last-child { top: 25px; }
.burger.on i:first-child { transform: translateY(4.5px) rotate(45deg); } .burger.on i:last-child { transform: translateY(-4.5px) rotate(-45deg); }
.tools { display: flex; align-items: center; gap: 10px; margin-left: 10px; padding-left: 14px; border-left: 1px solid var(--border); }
.langsw { position: relative; display: grid; grid-template-columns: 1fr 1fr; padding: 3px; border-radius: 99px; background: var(--inset); border: 1px solid var(--border); }
.langsw button { position: relative; z-index: 1; padding: 6px 12px; font-size: 12px; font-weight: 700; letter-spacing: 0.06em; color: var(--muted); border-radius: 99px; transition: color 0.3s; }
.langsw button.on { color: #060714; }
.langsw .thumb { position: absolute; z-index: 0; top: 3px; bottom: 3px; left: 3px; width: calc((100% - 6px) / 2); border-radius: 99px; background: linear-gradient(110deg, var(--c1), var(--c2)); transition: transform 0.5s var(--ease); box-shadow: 0 4px 14px -4px var(--c1); }
.themebtn { position: relative; width: 40px; height: 40px; border-radius: 50%; background: var(--surface); border: 1px solid var(--border); display: grid; place-items: center; color: var(--on); overflow: hidden; transition: transform 0.4s var(--ease), background 0.3s, box-shadow 0.3s; }
.themebtn:hover { transform: rotate(18deg) scale(1.1); background: var(--surface-2); box-shadow: 0 0 20px -4px var(--c2); }
.themebtn svg { width: 22px; height: 22px; overflow: visible; }
.themebtn .sun, .themebtn .moon { transform-origin: 12px 12px; transition: transform 0.7s var(--ease), opacity 0.4s; }
.themebtn.dark .sun { transform: rotate(-90deg) scale(0.2); opacity: 0; } .themebtn.dark .moon { transform: none; opacity: 1; }
.themebtn.light .moon { transform: rotate(90deg) scale(0.2); opacity: 0; } .themebtn.light .sun { transform: none; opacity: 1; }
@media (max-width: 860px) {
  .tools { margin: 10px 0 0; padding: 14px 0 0; border: 0; border-top: 1px solid var(--border); justify-content: space-between; }
  .burger { display: block; }
  .nav { position: fixed; inset: 72px 0 auto 0; flex-direction: column; align-items: stretch; padding: 16px 20px 24px; background: var(--hdr-solid); backdrop-filter: blur(20px); border-bottom: 1px solid var(--border); transform: translateY(-20px); opacity: 0; pointer-events: none; transition: 0.4s var(--ease); max-height: calc(100vh - 72px); overflow: auto; }
  .nav.on { transform: none; opacity: 1; pointer-events: auto; }
  .pop { position: static; width: auto; opacity: 1; transform: none; pointer-events: auto; display: none; margin-top: 6px; }
  .pop.on { display: grid; } .it { opacity: 1; transform: none; }
}
</style>
