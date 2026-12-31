<template>
  <v-card
    class="drs-dashboard h-100 d-flex flex-column justify-space-between"
    :lang="locale === 'zh' ? 'zh-Hans' : 'en'"
    rounded="lg"
    elevation="0"
  >
    <div class="drs-dash-head">
      <div class="drs-dash-brand">
        <v-icon icon="mdi-magnify" size="18" class="drs-dash-mark" aria-hidden="true" />
        <div class="drs-dash-titles">
          <div class="drs-dash-title">{{ tr('appTitle') }}</div>
          <div class="drs-dash-sub drs-mono">
            <span class="drs-dot" :class="status.e2ee_enabled ? 'drs-dot--ok' : 'drs-dot--warn'" />
            <span>{{ status.e2ee_enabled ? 'E2EE' : 'HTTP' }}</span>
            <span class="drs-sep">·</span>
            <span>{{ (status.indexer_backend || 'jackett').toUpperCase() }}</span>
            <span v-if="status.active_downloader" class="drs-sep">·</span>
            <span v-if="status.active_downloader">{{ status.active_downloader }}</span>
          </div>
        </div>
      </div>
      <v-btn
        v-if="allowRefresh"
        icon="mdi-refresh"
        variant="text"
        size="small"
        :loading="loading"
        :aria-label="tr('refresh')"
        class="drs-dash-refresh"
        @click="refresh"
      />
    </div>

    <div class="drs-dash-metrics drs-mono">
      <div class="drs-dash-stat">
        <span class="drs-dash-stat-val">
          <span class="drs-dot" :class="status.indexer_configured ? 'drs-dot--ok' : 'drs-dot--err'" />
          {{ status.indexer_count }}
        </span>
        <span class="drs-dash-stat-lbl">{{ tr('indexersUnit') }}</span>
      </div>
      <div class="drs-dash-stat">
        <span class="drs-dash-stat-val">
          <span class="drs-dot" :class="status.downloader_ok ? 'drs-dot--ok' : 'drs-dot--err'" />
          {{ taskCount }}
        </span>
        <span class="drs-dash-stat-lbl">{{ locale === 'zh' ? '任务' : 'tasks' }}</span>
      </div>
      <div class="drs-dash-stat drs-dash-stat--speed">
        <span class="drs-dash-stat-val">↓ {{ transfer.dl_speed_text }}</span>
        <span class="drs-dash-stat-lbl">↑ {{ transfer.up_speed_text }}</span>
      </div>
    </div>

    <div class="drs-dash-foot">
      <button type="button" class="drs-dash-cta" @click="openFullPage">
        <v-icon icon="mdi-magnify" size="16" aria-hidden="true" />
        <span>{{ locale === 'zh' ? '打开资源直搜' : 'Open Search Page' }}</span>
      </button>
    </div>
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
  --drs-border: rgba(var(--v-theme-on-surface), 0.09);
  --drs-raised: rgba(var(--v-theme-on-surface), 0.04);
  --drs-hover: rgba(var(--v-theme-on-surface), 0.08);
  --drs-fg: rgba(var(--v-theme-on-surface), 0.96);
  --drs-fg-2: rgba(var(--v-theme-on-surface), 0.72);
  --drs-fg-3: rgba(var(--v-theme-on-surface), 0.52);
  --drs-ok: #4cc38a;
  --drs-warn: #d9a036;
  --drs-err: #e5484d;

  max-inline-size: 100%;
  min-inline-size: 0;
  padding: 16px;
  gap: 16px;
  border: 1px solid var(--drs-border) !important;
  border-radius: 14px !important;
  font-family: 'Noto Sans SC', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', system-ui, -apple-system, sans-serif;
  line-break: strict;
  overflow-wrap: break-word;
}

.drs-mono {
  font-family: 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, monospace;
  font-variant-numeric: tabular-nums;
}

.drs-dash-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.drs-dash-brand {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  min-inline-size: 0;
}

.drs-dash-mark {
  margin-top: 2px;
  color: var(--drs-fg-2);
  flex-shrink: 0;
}

.drs-dash-titles {
  min-inline-size: 0;
}

.drs-dash-title {
  font-size: 15px;
  font-weight: 600;
  line-height: 1.3;
  color: var(--drs-fg);
}

.drs-dash-sub {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
  font-size: 12px;
  line-height: 1.3;
  color: var(--drs-fg-3);
}

.drs-dash-refresh {
  color: var(--drs-fg-3);
  margin: -4px -4px 0 0;
}

.drs-dot {
  display: inline-block;
  inline-size: 6px;
  block-size: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.drs-dot--ok { background: var(--drs-ok); }
.drs-dot--warn { background: var(--drs-warn); }
.drs-dot--err { background: var(--drs-err); }

.drs-sep {
  opacity: 0.5;
}

.drs-dash-metrics {
  display: grid;
  grid-template-columns: auto auto minmax(0, 1fr);
  gap: 16px;
  padding: 12px 0;
  border-top: 1px solid var(--drs-border);
  border-bottom: 1px solid var(--drs-border);
}

.drs-dash-stat {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-inline-size: 0;
}

.drs-dash-stat--speed {
  align-items: flex-end;
  text-align: right;
}

.drs-dash-stat-val {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 600;
  line-height: 1.3;
  color: var(--drs-fg);
}

.drs-dash-stat-lbl {
  font-size: 12px;
  line-height: 1.3;
  color: var(--drs-fg-3);
}

.drs-dash-foot {
  display: flex;
}

.drs-dash-cta {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  inline-size: 100%;
  min-block-size: 40px;
  padding: 0 16px;
  border: 1px solid var(--drs-border);
  border-radius: 8px;
  background: var(--drs-raised);
  color: var(--drs-fg);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 140ms cubic-bezier(0.22, 1, 0.36, 1),
    border-color 140ms cubic-bezier(0.22, 1, 0.36, 1),
    transform 140ms cubic-bezier(0.22, 1, 0.36, 1);
}

.drs-dash-cta:hover {
  background: var(--drs-hover);
}

.drs-dash-cta:active {
  transform: scale(0.98);
}

.drs-dash-cta:focus-visible {
  outline: 2px solid rgb(var(--v-theme-primary));
  outline-offset: 2px;
}
</style>
