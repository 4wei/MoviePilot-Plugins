<template>
  <v-card class="drs-dashboard h-100 d-flex flex-column justify-space-between" rounded="lg" :border="config?.attrs?.border !== false">
    <v-card-item class="pb-2">
      <template #prepend>
        <v-avatar color="primary" variant="tonal" size="36">
          <v-icon icon="mdi-magnify" size="20" aria-hidden="true" />
        </v-avatar>
      </template>
      <v-card-title class="text-subtitle-1 font-weight-bold text-wrap">{{ tr('appTitle') }}</v-card-title>
      <v-card-subtitle class="text-caption text-wrap">
        {{ status.active_downloader || 'Downloader' }} · {{ (status.indexer_backend || 'jackett').toUpperCase() }}
      </v-card-subtitle>
      <template #append>
        <v-chip
          size="x-small"
          :color="status.e2ee_enabled ? 'success' : 'warning'"
          variant="tonal"
          :prepend-icon="status.e2ee_enabled ? 'mdi-lock-check' : 'mdi-lock-open-outline'"
        >
          {{ status.e2ee_enabled ? 'E2EE' : 'HTTP' }}
        </v-chip>
      </template>
    </v-card-item>

    <v-card-text class="py-2">
      <div class="d-flex flex-wrap align-center ga-2 mb-3">
        <v-chip size="small" :color="status.indexer_configured ? 'success' : 'error'" variant="tonal" prepend-icon="mdi-radar">
          {{ status.indexer_count }} {{ tr('indexersUnit') }}
        </v-chip>
        <v-chip size="small" :color="status.downloader_ok ? 'success' : 'error'" variant="tonal" prepend-icon="mdi-download-network">
          {{ status.downloader_ok ? tr('downloaderOk') : tr('downloaderErr') }}
        </v-chip>
        <v-chip size="small" color="primary" variant="tonal" prepend-icon="mdi-format-list-bulleted">
          {{ taskCount }} {{ locale === 'zh' ? '任务' : 'tasks' }}
        </v-chip>
      </div>

      <div class="d-flex flex-wrap align-center justify-space-between ga-2 text-caption text-medium-emphasis drs-mono">
        <span>↓ {{ transfer.dl_speed_text }} · ↑ {{ transfer.up_speed_text }}</span>
        <v-btn
          v-if="allowRefresh"
          icon="mdi-refresh"
          variant="text"
          size="small"
          :loading="loading"
          :aria-label="tr('refresh')"
          @click="refresh"
        />
      </div>
    </v-card-text>

    <v-card-actions class="pt-0 px-4 pb-3">
      <v-btn
        color="primary"
        variant="flat"
        block
        min-height="44"
        prepend-icon="mdi-magnify"
        @click="openFullPage"
      >
        {{ locale === 'zh' ? '打开资源直搜' : 'Open Search Page' }}
      </v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { detectLocale, t } from '../utils/i18n.js'

const props = defineProps({
  config: { type: Object, default: () => ({}) },
  allowRefresh: { type: Boolean, default: true },
  api: { type: Object, default: null },
})

const emit = defineEmits(['switch'])
const locale = ref(detectLocale())
const tr = (key) => t(locale.value, key)

const loading = ref(false)
const taskCount = ref(0)
const status = reactive({
  e2ee_enabled: false,
  indexer_backend: 'jackett',
  indexer_configured: false,
  indexer_count: 0,
  active_downloader: '',
  downloader_ok: false,
})
const transfer = reactive({
  dl_speed_text: '0 B/s',
  up_speed_text: '0 B/s',
})

async function refresh() {
  if (!props.api) return
  loading.value = true
  try {
    const [stRes, tkRes] = await Promise.allSettled([
      props.api.get('plugin/DirectResourceSearch/status'),
      props.api.get('plugin/DirectResourceSearch/downloader/tasks?tag=ALL'),
    ])
    if (stRes.status === 'fulfilled') {
      const data = stRes.value?.data || stRes.value
      if (data && typeof data === 'object') {
        status.e2ee_enabled = Boolean(data.e2ee_enabled)
        status.indexer_backend = data.indexer_backend || 'jackett'
        status.indexer_configured = Boolean(data.indexer_configured)
        status.indexer_count = Array.isArray(data.indexers) ? data.indexers.length : 0
        status.active_downloader = data.active_downloader || ''
        status.downloader_ok = Boolean(data.downloader_ok)
      }
    }
    if (tkRes.status === 'fulfilled') {
      const data = tkRes.value?.data || tkRes.value
      if (data && Array.isArray(data.items)) {
        taskCount.value = data.items.length
      }
      if (data?.transfer) {
        transfer.dl_speed_text = data.transfer.dl_speed_text || '0 B/s'
        transfer.up_speed_text = data.transfer.up_speed_text || '0 B/s'
      }
    }
  } finally {
    loading.value = false
  }
}

function openFullPage() {
  const target = '#/plugin-app/DirectResourceSearch/main'
  if (typeof window !== 'undefined') {
    window.location.hash = target
  }
  emit('switch')
}

onMounted(() => {
  refresh()
})
</script>

<style scoped>
.drs-dashboard {
  max-inline-size: 100%;
  min-inline-size: 0;
  overflow-wrap: break-word;
}
.drs-mono {
  font-variant-numeric: tabular-nums;
}
</style>
