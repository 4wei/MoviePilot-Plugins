<template>
  <v-card rounded="lg">
    <v-card-title class="d-flex flex-wrap align-center justify-space-between ga-2 py-3">
      <span class="text-subtitle-1 font-weight-bold">{{ tr('configTitle') }}</span>
      <div class="d-flex align-center ga-2">
        <v-btn size="small" variant="tonal" min-height="36" @click="toggleLocale">
          {{ locale === 'zh' ? 'EN' : '中文' }}
        </v-btn>
        <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="$emit('close')" />
      </div>
    </v-card-title>
    <v-divider />
    <v-card-text class="drs-cfg-body">
      <v-alert type="info" variant="tonal" density="compact" class="mb-4">
        {{ tr('configNotice') }}
      </v-alert>

      <v-row dense>
        <v-col cols="12" md="6">
          <v-switch v-model="form.enabled" :label="tr('configEnable')" color="primary" density="compact" hide-details />
        </v-col>
        <v-col cols="12" md="6">
          <v-switch v-model="form.auto_remove_completed" :label="tr('configAutoRemove')" color="teal" density="compact" hide-details />
        </v-col>
        <v-col cols="12" md="6">
          <v-switch v-model="form.enable_e2ee" :label="tr('configE2EE')" color="success" density="compact" hide-details />
        </v-col>
        <v-col cols="12" md="6">
          <v-switch v-model="form.prefer_chinese_default" :label="tr('configPreferCn')" color="info" density="compact" hide-details />
        </v-col>
      </v-row>

      <v-divider class="my-3" />

      <v-row dense>
        <v-col cols="12" md="4">
          <v-select
            v-model="form.indexer_backend"
            :items="backendItems"
            :label="tr('configIndexerBackend')"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field
            v-model="form.downloader_name"
            label="默认下载器实例名（留空自动选择）"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
        <v-col cols="12" md="4">
          <v-select
            v-model="form.default_sort"
            :items="sortItems"
            item-title="title"
            item-value="value"
            :label="tr('sortLabel')"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
      </v-row>

      <v-row v-if="form.indexer_backend === 'jackett'" dense>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="form.jackett_host"
            label="Jackett URL（留空复用 JackettBridge）"
            placeholder="http://jackett:9117"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="form.jackett_api_key"
            label="Jackett API Key（留空复用 JackettBridge）"
            type="password"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
      </v-row>

      <v-row v-else dense>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="form.prowlarr_host"
            label="Prowlarr URL"
            placeholder="http://prowlarr:9696"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="form.prowlarr_api_key"
            label="Prowlarr API Key"
            type="password"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
      </v-row>

      <v-row dense>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.default_save_path" :label="tr('savePath')" variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="form.base_root" label="目录浏览根目录" variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="12">
          <v-textarea
            v-model="presetPathsText"
            label="常用目录预设（每行一个或逗号分隔）"
            rows="2"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
      </v-row>

      <v-row dense>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.default_tag" :label="tr('tagLabel')" variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field
            v-model.number="form.default_seeding_limit"
            :label="tr('seedingLimit')"
            type="number"
            :hint="tr('seedingHint')"
            persistent-hint
            variant="outlined"
            density="comfortable"
          />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.auto_remove_cron" label="自动移种 Cron" variant="outlined" density="comfortable" />
        </v-col>
      </v-row>

      <v-row dense class="mt-2">
        <v-col cols="12" md="6">
          <v-text-field
            v-model="defaultIndexersText"
            label="默认启用索引器 ID（留空=全部）"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field
            v-model="excludedIndexersText"
            label="排除索引器 ID（逗号分隔）"
            variant="outlined"
            density="comfortable"
          />
        </v-col>
      </v-row>

      <v-row dense>
        <v-col cols="12" sm="4">
          <v-text-field v-model.number="form.search_timeout" :label="tr('timeoutLabel')" type="number" variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="6" sm="4">
          <v-text-field v-model.number="form.search_budget" :label="tr('budgetLabel')" type="number" variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="6" sm="4">
          <v-text-field v-model.number="form.result_limit" :label="tr('limitLabel')" type="number" variant="outlined" density="comfortable" />
        </v-col>
      </v-row>
    </v-card-text>
    <v-divider />
    <v-card-actions class="d-flex flex-wrap justify-end ga-2 pa-3">
      <v-btn variant="text" min-height="44" @click="$emit('close')">{{ tr('cancel') }}</v-btn>
      <v-btn color="primary" variant="flat" min-height="44" @click="save">{{ tr('configSaveBtn') }}</v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { detectLocale, saveLocale, t } from '../utils/i18n.js'

const props = defineProps({
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: null },
})

const emit = defineEmits(['save', 'close', 'switch'])

const locale = ref(detectLocale())
const tr = (key) => t(locale.value, key)
function toggleLocale() {
  locale.value = locale.value === 'zh' ? 'en' : 'zh'
  saveLocale(locale.value)
}

const backendItems = [
  { title: 'Jackett (Torznab)', value: 'jackett' },
  { title: 'Prowlarr (API v1)', value: 'prowlarr' },
]

const sortItems = [
  { title: 'Seeders', value: 'seeders' },
  { title: 'Size', value: 'size' },
  { title: 'Date', value: 'pubdate' },
]

const form = reactive({
  enabled: false,
  indexer_backend: 'jackett',
  jackett_host: '',
  jackett_api_key: '',
  prowlarr_host: '',
  prowlarr_api_key: '',
  default_save_path: '/downloads/direct',
  base_root: '/downloads',
  preset_save_paths: ['/downloads/direct'],
  downloader_name: '',
  default_tag: 'DIRECT',
  default_seeding_limit: 0,
  auto_remove_completed: true,
  auto_remove_cron: '*/1 * * * *',
  search_timeout: 18,
  search_budget: 25,
  result_limit: 50,
  default_indexers: [],
  excluded_indexers: [],
  enable_e2ee: true,
  prefer_chinese_default: true,
  default_sort: 'seeders',
})

const presetPathsText = ref('/downloads/direct')
const defaultIndexersText = ref('')
const excludedIndexersText = ref('')

function splitList(text) {
  return String(text || '')
    .split(/[\r\n,]+/)
    .map((x) => x.trim())
    .filter(Boolean)
}

watch(
  () => props.initialConfig,
  (val) => {
    if (val && typeof val === 'object') {
      Object.assign(form, val)
      presetPathsText.value = Array.isArray(val.preset_save_paths)
        ? val.preset_save_paths.join('\n')
        : String(val.default_save_path || '/downloads/direct')
      defaultIndexersText.value = Array.isArray(val.default_indexers) ? val.default_indexers.join(', ') : ''
      excludedIndexersText.value = Array.isArray(val.excluded_indexers) ? val.excluded_indexers.join(', ') : ''
    }
  },
  { immediate: true, deep: true }
)

function save() {
  emit('save', {
    ...form,
    preset_save_paths: splitList(presetPathsText.value),
    default_indexers: splitList(defaultIndexersText.value),
    excluded_indexers: splitList(excludedIndexersText.value),
  })
}
</script>

<style scoped>
.drs-cfg-body {
  max-block-size: min(72dvh, 640px);
  overflow-y: auto;
  font-family: 'Noto Sans SC', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', system-ui, -apple-system, sans-serif;
  line-break: strict;
}
</style>
