<template>
  <AppPage :api="api" :plugin-id="pluginId" nav-key="main" />
</template>

<script setup>
import AppPage from './AppPage.vue'

defineProps({
  api: { type: Object, required: true },
  pluginId: { type: String, default: 'DirectResourceSearch' },
})
</script>
