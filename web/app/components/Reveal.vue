<script setup lang="ts">
const props = defineProps<{ tag?: string; delay?: number }>()
const el = ref<HTMLElement>()
const shown = ref(false)
onMounted(() => {
  const node = el.value!
  const io = new IntersectionObserver(
    ([e]) => { if (e!.isIntersecting) { shown.value = true; io.disconnect() } },
    { threshold: 0.12, rootMargin: '0px 0px -40px 0px' },
  )
  io.observe(node)
  onBeforeUnmount(() => io.disconnect())
})
</script>
<template>
  <component :is="tag || 'div'" ref="el" class="reveal" :class="{ in: shown }" :style="{ '--rd': (delay || 0) + 'ms' }">
    <slot />
  </component>
</template>
