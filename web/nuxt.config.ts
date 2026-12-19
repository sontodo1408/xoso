// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  devtools: { enabled: false },
  // lightningcss làm mất `backdrop-filter` không tiền tố -> dùng esbuild để giữ cả hai
  vite: { build: { cssMinify: 'esbuild' } },
  css: ['~/assets/main.css'],
  app: {
    // GitHub Pages: đặt NUXT_APP_BASE_URL=/<tên-repo>/ khi build
    baseURL: process.env.NUXT_APP_BASE_URL || '/',
    pageTransition: { name: 'page', mode: 'out-in' },
    head: {
      htmlAttrs: { lang: 'vi' },
      title: 'Vietlott Lab — Dữ liệu & thống kê xổ số',
      meta: [
        { name: 'description', content: 'Thống kê trực quan kết quả Power 6/55, Mega 6/45, Lotto 5/35, Keno, Max 3D, Bingo18 từ dữ liệu Vietlott, cập nhật hằng ngày.' },
        { name: 'theme-color', content: '#070815' },
      ],
      link: [
        { rel: 'icon', type: 'image/png', href: (process.env.NUXT_APP_BASE_URL || '/') + 'favicon.png' },
        { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
        { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
        { rel: 'stylesheet', href: 'https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap' },
      ],
      script: [{ innerHTML: "document.documentElement.classList.add('js');try{var t=localStorage.getItem('theme');if(!t)t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';document.documentElement.dataset.theme=t}catch(e){document.documentElement.dataset.theme='dark'}" }],
    },
  },
  nitro: { prerender: { crawlLinks: true, routes: ['/'] } },
})
