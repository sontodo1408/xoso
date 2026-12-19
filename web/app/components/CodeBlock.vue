<script setup lang="ts">
const props = defineProps<{ code: string; title?: string; lang?: string }>()
const done = ref(false)
async function copy() {
  try { await navigator.clipboard.writeText(props.code); done.value = true; setTimeout(() => (done.value = false), 1600) } catch {}
}
</script>
<template>
  <div class="glass cb">
    <header :class="{ bare: !title }">
      <h3 v-if="title">{{ title }}<small v-if="lang" class="mono">{{ lang }}</small></h3>
      <button class="cp" @click="copy">{{ done ? tr('py.copied') : tr('py.copy') }}</button>
    </header>
    <pre class="mono"><code>{{ code }}</code></pre>
  </div>
</template>
<style scoped>
.cb { padding: 20px; min-width: 0; max-width: 100%; }
header { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 12px; }
h3 { font-size: 16px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
h3 small { font-size: 11px; padding: 2px 9px; border-radius: 99px; background: var(--surface-2); color: var(--muted); font-weight: 500; }
pre { margin: 0; padding: 16px; background: var(--inset); border-radius: 14px; overflow: auto; font-size: 12.5px; line-height: 1.65; color: var(--code); white-space: pre; tab-size: 2; }
code { background: none; padding: 0; }
.bare { position: absolute; top: 28px; right: 28px; margin: 0; z-index: 1; }
.cb { position: relative; }
.cp { padding: 6px 14px; border-radius: 99px; background: var(--surface-2); font-size: 13px; flex: none; transition: background 0.3s, transform 0.3s var(--ease); }
.cp:hover { background: var(--c1); transform: scale(1.06); }
</style>
