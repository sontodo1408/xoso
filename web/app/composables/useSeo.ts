// Thẻ SEO cho từng trang: title, description, canonical, Open Graph, Twitter, JSON-LD.
// Nội dung đi theo ngôn ngữ hiện tại (tr), nên đổi VI/EN thì thẻ cũng đổi.
export const REPO_URL = 'https://github.com/sontodo1408/xoso'

export function usePageSeo(opts: {
  title: () => string
  description: () => string
  path: string // ví dụ '/docs/faq/'
  jsonld?: () => object | object[]
}) {
  const site = useRuntimeConfig().public.siteUrl as string
  const url = site + opts.path
  useHead({
    title: opts.title,
    link: [{ rel: 'canonical', href: url }],
    meta: [
      { name: 'description', content: opts.description },
      { property: 'og:title', content: opts.title },
      { property: 'og:description', content: opts.description },
      { property: 'og:url', content: url },
      { property: 'og:locale', content: () => (lang.value === 'vi' ? 'vi_VN' : 'en_US') },
      { name: 'twitter:title', content: opts.title },
      { name: 'twitter:description', content: opts.description },
    ],
    script: opts.jsonld
      ? [{ type: 'application/ld+json', innerHTML: () => JSON.stringify(opts.jsonld!()) }]
      : [],
  })
}
