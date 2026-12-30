<template>
  <div class="drs-root pa-2 pa-md-4">
    <!-- Header -->
    <v-card class="mb-4" rounded="lg" elevation="1">
      <v-card-text class="d-flex flex-wrap align-center justify-space-between ga-3 py-3">
        <div class="d-flex align-center ga-3">
          <v-avatar color="primary" variant="tonal" size="40">
            <v-icon icon="mdi-magnify" size="24" />
          </v-avatar>
          <div>
            <div class="text-h6 font-weight-bold">{{ tr('appTitle') }}</div>
            <div class="text-caption text-medium-emphasis">{{ tr('appSubtitle') }}</div>
          </div>
        </div>
        <div class="d-flex align-center flex-wrap ga-2">
          <v-chip
            size="small"
            :color="e2eeActive ? 'success' : 'warning'"
            variant="tonal"
            :prepend-icon="e2eeActive ? 'mdi-lock-check' : 'mdi-lock-open-outline'"
            :title="e2eeActive ? `X25519 + ChaCha20-Poly1305 · ${e2eeKeyId}` : ''"
          >
            {{ e2eeActive ? tr('e2eeOn') : tr('e2eeOff') }}
          </v-chip>
          <v-chip size="small" :color="status.indexer_configured ? 'success' : 'error'" variant="tonal" prepend-icon="mdi-radar">
            {{ (status.indexer_backend || 'jackett').toUpperCase() }} {{ status.indexers.length }} {{ tr('indexersUnit') }}
          </v-chip>
          <v-chip size="small" :color="status.downloader_ok ? 'success' : 'error'" variant="tonal" prepend-icon="mdi-download-network">
            {{ status.active_downloader || 'DL' }} {{ status.downloader_ok ? tr('downloaderOk') : tr('downloaderErr') }}
          </v-chip>
          <v-btn size="small" variant="tonal" color="info" prepend-icon="mdi-shield-check" @click="openPreflight">
            {{ tr('envCheck') }}
          </v-btn>
          <v-btn size="small" variant="tonal" prepend-icon="mdi-speedometer" @click="openSpeedTest">
            {{ tr('speedTest') }}
          </v-btn>
          <v-btn size="small" variant="outlined" @click="toggleLocale">
            {{ locale === 'zh' ? 'EN' : '中文' }}
          </v-btn>
        </div>
      </v-card-text>
      <v-divider />
      <v-tabs v-model="activeTab" color="primary" density="comfortable">
        <v-tab value="search" prepend-icon="mdi-magnify">{{ tr('tabSearch') }}</v-tab>
        <v-tab value="tasks" prepend-icon="mdi-download-multiple">
          {{ tr('tabTasks') }}
          <v-badge v-if="tasks.length > 0" :content="tasks.length" color="primary" inline class="ml-1" />
        </v-tab>
        <v-tab value="settings" prepend-icon="mdi-cog-outline">{{ tr('tabSettings') }}</v-tab>
      </v-tabs>
    </v-card>

    <!-- Tab 1: Search -->
    <div v-show="activeTab === 'search'">
      <v-card class="mb-4" rounded="lg" elevation="1">
        <v-card-text class="pb-3">
          <v-row dense align="center">
            <v-col cols="12" md="7">
              <v-text-field
                v-model="keyword"
                :label="tr('searchPlaceholder')"
                prepend-inner-icon="mdi-magnify"
                variant="outlined"
                density="comfortable"
                clearable
                hide-details
                @keyup.enter="doSearch"
              />
            </v-col>
            <v-col cols="6" md="2">
              <v-select
                v-model="sortBy"
                :items="sortOptions"
                item-title="title"
                item-value="value"
                :label="tr('sortLabel')"
                variant="outlined"
                density="comfortable"
                hide-details
              />
            </v-col>
            <v-col cols="6" md="1">
              <v-text-field
                v-model.number="minSeeders"
                :label="tr('minSeeders')"
                type="number"
                min="0"
                variant="outlined"
                density="comfortable"
                hide-details
              />
            </v-col>
            <v-col cols="12" md="2">
              <v-btn color="primary" block size="large" :loading="searching" prepend-icon="mdi-magnify" @click="doSearch">
                {{ tr('searchBtn') }}
              </v-btn>
            </v-col>
          </v-row>

          <div class="d-flex flex-wrap align-center justify-space-between ga-2 mt-3">
            <div class="d-flex flex-wrap align-center ga-2">
              <span class="text-caption text-medium-emphasis">{{ tr('categoryLabel') }}</span>
              <v-chip-group v-model="category" selected-class="text-primary" mandatory>
                <v-chip v-for="c in categories" :key="c.value" :value="c.value" size="small" filter variant="tonal">
                  {{ c.title }}
                </v-chip>
              </v-chip-group>
            </div>
            <v-switch v-model="preferChinese" :label="tr('preferChinese')" color="success" density="compact" hide-details class="flex-grow-0" />
          </div>

          <div class="d-flex flex-wrap align-center justify-space-between ga-2 mt-2">
            <div class="d-flex flex-wrap align-center ga-2">
              <v-btn size="x-small" variant="tonal" prepend-icon="mdi-tune" @click="showIndexers = !showIndexers">
                {{ tr('selectedIndexers') }} {{ selectedIndexers.length }} {{ tr('indexersUnit') }}
              </v-btn>
              <v-btn v-if="showIndexers" size="x-small" variant="text" @click="selectAllIndexers">{{ tr('selectAll') }}</v-btn>
              <v-btn v-if="showIndexers" size="x-small" variant="text" @click="selectedIndexers = []">{{ tr('selectNone') }}</v-btn>
            </div>
            <v-text-field
              v-if="results.length > 0"
              v-model="localFilter"
              :placeholder="tr('localFilterPlaceholder')"
              prepend-inner-icon="mdi-filter-outline"
              variant="outlined"
              density="compact"
              clearable
              hide-details
              style="max-width: 240px;"
            />
          </div>

          <v-expand-transition>
            <div v-if="showIndexers" class="mt-3 pt-3" style="border-top: 1px solid rgba(128,128,128,0.2);">
              <div class="d-flex flex-wrap ga-1">
                <v-chip
                  v-for="idx in status.indexers"
                  :key="idx.id"
                  size="small"
                  :color="selectedIndexers.includes(idx.id) ? 'primary' : undefined"
                  :variant="selectedIndexers.includes(idx.id) ? 'flat' : 'outlined'"
                  @click="toggleIndexer(idx.id)"
                >
                  {{ idx.name }}
                </v-chip>
              </div>
            </div>
          </v-expand-transition>
        </v-card-text>
      </v-card>

      <!-- Search summary -->
      <v-card v-if="searchMeta" class="mb-3" rounded="lg" variant="tonal">
        <v-card-text class="py-2 d-flex flex-wrap align-center justify-space-between ga-2">
          <div class="text-body-2">
            <strong>{{ searchMeta.keyword }}</strong> ·
            {{ tr('hitSummary') }} <strong>{{ searchMeta.raw_count }}</strong> ·
            {{ tr('dedupSummary') }} <strong>{{ filteredResults.length }}</strong> ·
            {{ tr('elapsedSummary') }} <strong>{{ (searchMeta.elapsed_ms / 1000).toFixed(1) }}s</strong>
          </div>
          <div class="d-flex flex-wrap ga-1">
            <v-chip
              v-for="st in searchMeta.stats"
              :key="st.id"
              size="x-small"
              :color="!st.ok ? 'error' : st.count > 0 ? 'success' : 'default'"
              variant="tonal"
            >
              {{ st.name }}: {{ st.ok ? st.count : 'ERR' }} ({{ (st.ms / 1000).toFixed(1) }}s)
            </v-chip>
          </div>
        </v-card-text>
      </v-card>

      <!-- File type & CN filters -->
      <v-card v-if="results.length > 0" class="mb-3" rounded="lg" elevation="1">
        <v-card-text class="py-2 d-flex flex-wrap align-center justify-space-between ga-2">
          <div class="d-flex flex-wrap align-center ga-1">
            <span class="text-caption text-medium-emphasis mr-1">{{ tr('typeLabel') }}</span>
            <v-chip
              v-for="ft in availableFileTypes"
              :key="ft.code"
              size="x-small"
              :color="fileTypeFilter === ft.code ? (ft.color || 'primary') : undefined"
              :variant="fileTypeFilter === ft.code ? 'flat' : 'tonal'"
              @click="fileTypeFilter = ft.code"
            >
              {{ ft.label }} ({{ ft.count }})
            </v-chip>
          </div>
          <v-chip
            size="small"
            :color="onlyChinese ? 'success' : undefined"
            :variant="onlyChinese ? 'flat' : 'outlined'"
            prepend-icon="mdi-translate"
            @click="onlyChinese = !onlyChinese"
          >
            {{ tr('onlyChinese') }} ({{ chineseCount }})
          </v-chip>
        </v-card-text>
      </v-card>

      <!-- Results table -->
      <v-card rounded="lg" elevation="1">
        <v-progress-linear v-if="searching" indeterminate color="primary" />
        <v-table v-if="filteredResults.length > 0" density="comfortable" hover>
          <thead>
            <tr>
              <th>{{ tr('colTitle') }}</th>
              <th class="text-right" style="width: 110px;">{{ tr('colSize') }}</th>
              <th class="text-center" style="width: 110px;">{{ tr('colPeers') }}</th>
              <th style="width: 135px;">{{ tr('colDate') }}</th>
              <th class="text-right" style="width: 180px;">{{ tr('colActions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(item, i) in filteredResults" :key="item.infohash || (item.indexer_id + '-' + i)">
              <td class="py-2">
                <div class="text-body-2 font-weight-medium" style="word-break: break-word;">{{ item.title }}</div>
                <div class="d-flex flex-wrap ga-1 mt-1">
                  <v-chip v-if="item.is_chinese" size="x-small" color="success" variant="flat">{{ tr('badgeChinese') }}</v-chip>
                  <v-chip v-if="item.file_type && item.file_type !== 'other'" size="x-small" :color="fileTypeColor(item.file_type)" variant="tonal">
                    {{ fileTypeLabel(item.file_type) }}
                  </v-chip>
                  <v-chip v-for="site in item.sites" :key="site" size="x-small" color="primary" variant="tonal">{{ site }}</v-chip>
                  <v-chip size="x-small" variant="outlined">{{ item.is_magnet ? tr('badgeMagnet') : tr('badgeTorrent') }}</v-chip>
                </div>
              </td>
              <td class="text-right text-body-2 text-no-wrap">{{ item.size_text }}</td>
              <td class="text-center text-no-wrap">
                <v-chip size="small" :color="item.seeders >= 20 ? 'success' : item.seeders >= 5 ? 'warning' : 'default'" variant="tonal" class="font-weight-bold">
                  {{ item.seeders }} / {{ item.leechers }}
                </v-chip>
              </td>
              <td class="text-caption text-no-wrap">{{ item.pubdate || '-' }}</td>
              <td class="text-right text-no-wrap">
                <v-btn size="small" color="primary" variant="flat" prepend-icon="mdi-download" class="mr-1" @click="openDownloadDialog(item)">
                  {{ tr('btnDownload') }}
                </v-btn>
                <v-btn v-if="item.magnet || item.download_url" size="small" icon="mdi-content-copy" variant="text" :title="tr('btnCopy')" @click="copyText(item.magnet || item.download_url)" />
                <v-btn
                  v-if="safeHttpUrl(item.details_url)"
                  size="small"
                  icon="mdi-open-in-new"
                  variant="text"
                  :title="tr('btnOpen')"
                  :href="safeHttpUrl(item.details_url)"
                  target="_blank"
                  rel="noopener noreferrer"
                />
              </td>
            </tr>
          </tbody>
        </v-table>
        <v-card-text v-else class="text-center py-10 text-medium-emphasis">
          <v-icon :icon="searching ? 'mdi-loading' : 'mdi-database-search-outline'" size="48" class="mb-2" />
          <div v-if="!status.indexer_configured && !searching">
            <div class="mb-3">{{ tr('notConfiguredHint') }}</div>
            <div class="d-flex justify-center ga-2 flex-wrap">
              <v-btn color="primary" variant="flat" prepend-icon="mdi-magic-staff" @click="openWizard">
                {{ tr('setupWizard') }}
              </v-btn>
              <v-btn variant="tonal" prepend-icon="mdi-cog-outline" @click="activeTab = 'settings'">
                {{ tr('goSettings') }}
              </v-btn>
            </div>
          </div>
          <div v-else-if="searching">{{ tr('searching') }}</div>
          <div v-else>
            <div class="mb-3">{{ tr('emptySearch') }}</div>
            <div class="d-flex justify-center align-center flex-wrap ga-2">
              <span class="text-caption">{{ tr('trySample') }}</span>
              <v-chip v-for="sample in ['Ubuntu', 'LibreOffice', 'Python']" :key="sample" size="small" variant="outlined" @click="runSampleSearch(sample)">
                {{ sample }}
              </v-chip>
            </div>
          </div>
        </v-card-text>
      </v-card>
    </div>

    <!-- Tab 2: Downloader Management -->
    <div v-show="activeTab === 'tasks'">
      <v-card rounded="lg" elevation="1">
        <v-card-text class="d-flex flex-wrap align-center justify-space-between ga-2 py-3">
          <div class="d-flex flex-wrap align-center ga-2">
            <v-select
              v-if="status.downloaders && status.downloaders.length > 0"
              v-model="selectedDownloader"
              :items="status.downloaders"
              item-title="name"
              item-value="name"
              :label="tr('dlInstance')"
              variant="outlined"
              density="compact"
              hide-details
              style="min-width: 180px;"
              @update:model-value="fetchTasks"
            />
            <v-select
              v-model="taskTagFilter"
              :items="taskTagOptions"
              item-title="title"
              item-value="value"
              :label="tr('tasksTagFilter')"
              variant="outlined"
              density="compact"
              hide-details
              style="min-width: 160px;"
              @update:model-value="fetchTasks"
            />
            <v-chip size="small" color="info" variant="tonal">
              ↓ {{ transfer.dl_speed_text }} · ↑ {{ transfer.up_speed_text }}
            </v-chip>
          </div>
          <div class="d-flex flex-wrap align-center ga-2">
            <v-switch v-model="autoRefreshTasks" :label="tr('autoRefresh')" color="primary" density="compact" hide-details class="mr-2" />
            <v-btn size="small" variant="tonal" color="teal" prepend-icon="mdi-broom" :loading="cleaning" @click="cleanupCompleted">
              {{ tr('cleanupNow') }}
            </v-btn>
            <v-btn size="small" variant="tonal" prepend-icon="mdi-refresh" :loading="loadingTasks" @click="fetchTasks">
              {{ tr('refresh') }}
            </v-btn>
          </div>
        </v-card-text>
        <v-divider />
        <v-table v-if="tasks.length > 0" density="comfortable" hover>
          <thead>
            <tr>
              <th>{{ tr('colTaskName') }}</th>
              <th style="width: 160px;">{{ tr('colProgress') }}</th>
              <th style="width: 140px;">{{ tr('colSpeed') }}</th>
              <th style="width: 120px;">{{ tr('colState') }}</th>
              <th class="text-right" style="width: 220px;">{{ tr('colActions') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="task in tasks" :key="task.hash">
              <td class="py-2">
                <div class="text-body-2 font-weight-medium" style="word-break: break-word;">{{ task.name }}</div>
                <div class="text-caption text-medium-emphasis">
                  {{ task.size_text }} · {{ task.save_path }}
                  <span v-if="task.tags"> · [{{ task.tags }}]</span>
                </div>
              </td>
              <td>
                <v-progress-linear :model-value="task.progress" color="primary" height="8" rounded />
                <div class="text-caption mt-1">{{ task.progress }}%</div>
              </td>
              <td class="text-caption">
                <div>↓ {{ task.dlspeed_text }}</div>
                <div>↑ {{ task.upspeed_text }}</div>
              </td>
              <td><v-chip size="x-small" variant="tonal">{{ task.state }}</v-chip></td>
              <td class="text-right text-no-wrap">
                <v-btn icon="mdi-pause" size="x-small" variant="text" :title="tr('btnPause')" @click="taskAction('pause', task.hash)" />
                <v-btn icon="mdi-play" size="x-small" variant="text" :title="tr('btnResume')" @click="taskAction('resume', task.hash)" />
                <v-btn icon="mdi-bullhorn" size="x-small" variant="text" :title="tr('btnReannounce')" @click="taskAction('reannounce', task.hash)" />
                <v-btn icon="mdi-file-tree" size="x-small" variant="text" :title="tr('btnFiles')" @click="openFilesDialog(task)" />
                <v-btn icon="mdi-tray-remove" size="x-small" variant="text" color="warning" :title="tr('btnRemoveKeep')" @click="taskAction('delete', task.hash, false)" />
                <v-btn icon="mdi-delete-forever" size="x-small" variant="text" color="error" :title="tr('btnDeleteAll')" @click="openDeleteConfirm(task)" />
              </td>
            </tr>
          </tbody>
        </v-table>
        <v-card-text v-else class="text-center py-10 text-medium-emphasis">{{ tr('emptyTasks') }}</v-card-text>
      </v-card>
    </div>

    <!-- Tab 3: Integrated Settings -->
    <div v-show="activeTab === 'settings'">
      <v-card rounded="lg" elevation="1">
        <v-card-title class="d-flex align-center justify-space-between py-3">
          <div class="d-flex align-center ga-2">
            <v-icon icon="mdi-cog-outline" color="primary" />
            <span class="text-subtitle-1 font-weight-bold">{{ tr('settingsTitle') }}</span>
          </div>
          <div class="d-flex align-center flex-wrap ga-2">
            <v-btn variant="tonal" prepend-icon="mdi-sync" :loading="syncingSources" @click="syncSources">
              {{ tr('syncSourcesBtn') }}
            </v-btn>
            <v-btn variant="tonal" prepend-icon="mdi-magic-staff" @click="openWizard">
              {{ tr('setupWizard') }}
            </v-btn>
            <v-btn color="primary" variant="flat" prepend-icon="mdi-content-save" :loading="savingConfig" @click="saveConfig">
              {{ tr('saveApplyBtn') }}
            </v-btn>
          </div>
        </v-card-title>
        <v-divider />
        <v-card-text>
          <v-alert type="info" variant="tonal" density="compact" class="mb-4">
            {{ tr('configNotice') }}
          </v-alert>

          <div class="text-subtitle-2 font-weight-bold mb-2">{{ tr('sectionIndexer') }}</div>
          <v-row dense>
            <v-col cols="12" md="4">
              <v-select
                v-model="cfgForm.indexer_backend"
                :items="backendItems"
                :label="tr('configIndexerBackend')"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <template v-if="cfgForm.indexer_backend === 'jackett'">
              <v-col cols="12" md="4">
                <v-text-field
                  v-model="cfgForm.jackett_host"
                  label="Jackett URL"
                  placeholder="http://jackett:9117"
                  variant="outlined"
                  density="comfortable"
                />
              </v-col>
              <v-col cols="12" md="4">
                <v-text-field
                  v-model="cfgForm.jackett_api_key"
                  label="Jackett API Key"
                  type="password"
                  :placeholder="tr('apiKeyPlaceholder')"
                  variant="outlined"
                  density="comfortable"
                />
              </v-col>
            </template>
            <template v-else>
              <v-col cols="12" md="4">
                <v-text-field
                  v-model="cfgForm.prowlarr_host"
                  label="Prowlarr URL"
                  placeholder="http://prowlarr:9696"
                  variant="outlined"
                  density="comfortable"
                />
              </v-col>
              <v-col cols="12" md="4">
                <v-text-field
                  v-model="cfgForm.prowlarr_api_key"
                  label="Prowlarr API Key"
                  type="password"
                  :placeholder="tr('apiKeyPlaceholder')"
                  variant="outlined"
                  density="comfortable"
                />
              </v-col>
            </template>
            <v-col cols="12" md="6">
              <v-text-field v-model="cfgDefaultIdxText" :label="tr('defaultIdxLabel')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" md="6">
              <v-text-field v-model="cfgExcludedIdxText" :label="tr('excludedIdxLabel')" variant="outlined" density="comfortable" />
            </v-col>
          </v-row>

          <v-divider class="my-4" />
          <div class="text-subtitle-2 font-weight-bold mb-2">{{ tr('sectionDownloader') }}</div>
          <v-row dense>
            <v-col cols="12" md="4">
              <v-select
                v-model="cfgForm.downloader_name"
                :items="downloaderSelectItems"
                item-title="title"
                item-value="value"
                :label="tr('dlInstance')"
                :hint="tr('downloaderSelectHint')"
                persistent-hint
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12" md="4">
              <v-text-field v-model="cfgForm.default_save_path" :label="tr('savePath')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" md="4">
              <v-text-field v-model="cfgForm.base_root" :label="tr('baseRootLabel')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" md="6">
              <v-textarea v-model="cfgPresetPathsText" :label="tr('presetPathsLabel')" rows="2" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6" md="2">
              <v-text-field v-model="cfgForm.default_tag" :label="tr('tagLabel')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6" md="2">
              <v-text-field v-model.number="cfgForm.default_seeding_limit" :label="tr('seedingLimit')" type="number" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" md="2">
              <v-text-field v-model="cfgForm.auto_remove_cron" :label="tr('cronLabel')" variant="outlined" density="comfortable" />
            </v-col>
          </v-row>

          <v-divider class="my-4" />
          <div class="text-subtitle-2 font-weight-bold mb-2">{{ tr('sectionSecurity') }}</div>
          <v-row dense>
            <v-col cols="12" md="4">
              <v-switch v-model="cfgForm.enable_e2ee" :label="tr('configE2EE')" color="success" density="compact" hide-details />
            </v-col>
            <v-col cols="12" md="4">
              <v-switch v-model="cfgForm.auto_remove_completed" :label="tr('configAutoRemove')" color="teal" density="compact" hide-details />
            </v-col>
            <v-col cols="12" md="4">
              <v-switch v-model="cfgForm.prefer_chinese_default" :label="tr('configPreferCn')" color="info" density="compact" hide-details />
            </v-col>
            <v-col cols="6" md="3" class="mt-2">
              <v-select v-model="cfgForm.default_sort" :items="sortOptions" item-title="title" item-value="value" :label="tr('sortLabel')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6" md="3" class="mt-2">
              <v-text-field v-model.number="cfgForm.search_timeout" :label="tr('timeoutLabel')" type="number" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6" md="3" class="mt-2">
              <v-text-field v-model.number="cfgForm.search_budget" :label="tr('budgetLabel')" type="number" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6" md="3" class="mt-2">
              <v-text-field v-model.number="cfgForm.result_limit" :label="tr('limitLabel')" type="number" variant="outlined" density="comfortable" />
            </v-col>
          </v-row>
        </v-card-text>
        <v-divider />
        <v-card-actions class="px-4 py-3">
          <v-btn variant="tonal" color="info" prepend-icon="mdi-shield-check" @click="openPreflight">
            {{ tr('envCheck') }}
          </v-btn>
          <v-spacer />
          <div class="d-flex align-center flex-wrap ga-2">
            <v-btn variant="tonal" prepend-icon="mdi-sync" :loading="syncingSources" @click="syncSources">
              {{ tr('syncSourcesBtn') }}
            </v-btn>
            <v-btn variant="tonal" prepend-icon="mdi-magic-staff" @click="openWizard">
              {{ tr('setupWizard') }}
            </v-btn>
            <v-btn color="primary" variant="flat" prepend-icon="mdi-content-save" :loading="savingConfig" @click="saveConfig">
              {{ tr('saveApplyBtn') }}
            </v-btn>
          </div>
        </v-card-actions>
      </v-card>
    </div>

    <!-- Download Dialog -->
    <v-dialog v-model="downloadDialog" max-width="560">
      <v-card rounded="lg">
        <v-card-title>{{ tr('dlDialogTitle') }}</v-card-title>
        <v-divider />
        <v-card-text>
          <div class="text-body-2 font-weight-medium mb-3" style="word-break: break-word;">{{ downloadTarget?.title }}</div>
          <v-select
            v-if="status.downloaders && status.downloaders.length > 0"
            v-model="downloadForm.downloader"
            :items="status.downloaders"
            item-title="name"
            item-value="name"
            :label="tr('dlInstance')"
            variant="outlined"
            density="comfortable"
            class="mb-2"
          />
          <v-combobox
            v-model="downloadForm.save_path"
            :items="availableDirs"
            :label="tr('savePath')"
            variant="outlined"
            density="comfortable"
            class="mb-2"
          />
          <v-row dense>
            <v-col cols="6">
              <v-text-field v-model="downloadForm.tag" :label="tr('tagLabel')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6">
              <v-text-field
                v-model.number="downloadForm.seeding_time_limit"
                :label="tr('seedingLimit')"
                type="number"
                :hint="tr('seedingHint')"
                persistent-hint
                variant="outlined"
                density="comfortable"
              />
            </v-col>
          </v-row>
          <div class="d-flex ga-4 mt-2">
            <v-switch v-model="downloadForm.paused" :label="tr('pausedStart')" density="compact" hide-details />
            <v-switch v-model="downloadForm.sequential" :label="tr('sequential')" density="compact" hide-details />
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="downloadDialog = false">{{ tr('cancel') }}</v-btn>
          <v-btn color="primary" variant="flat" :loading="submittingDownload" @click="submitDownload">{{ tr('confirmDownload') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Delete-with-files Confirmation Dialog -->
    <v-dialog v-model="deleteConfirmDialog" max-width="460">
      <v-card rounded="lg">
        <v-card-title class="text-error">{{ tr('confirmDeleteTitle') }}</v-card-title>
        <v-divider />
        <v-card-text>
          <div class="mb-2">{{ tr('confirmDeleteBody') }}</div>
          <div class="text-body-2 font-weight-bold" style="word-break: break-word;">{{ deleteConfirmTask?.name }}</div>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="deleteConfirmDialog = false">{{ tr('cancel') }}</v-btn>
          <v-btn color="error" variant="flat" @click="confirmDeleteWithFiles">{{ tr('confirmDeleteBtn') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Files Dialog -->
    <v-dialog v-model="filesDialog" max-width="640">
      <v-card rounded="lg">
        <v-card-title>{{ tr('filesTitle') }}</v-card-title>
        <v-divider />
        <v-card-text style="max-height: 420px; overflow-y: auto;">
          <v-table density="compact">
            <tbody>
              <tr v-for="f in taskFiles" :key="f.index">
                <td style="word-break: break-word;">{{ f.name }}</td>
                <td class="text-right text-no-wrap">{{ f.size_text }}</td>
                <td class="text-right text-no-wrap">{{ f.progress }}%</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="filesDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Preflight Dialog -->
    <v-dialog v-model="preflightDialog" max-width="640">
      <v-card rounded="lg">
        <v-card-title>{{ tr('preflightTitle') }}</v-card-title>
        <v-divider />
        <v-card-text>
          <div v-if="preflightLoading" class="text-center py-6">{{ tr('preflightRunning') }}</div>
          <v-list v-else lines="two">
            <v-list-item v-for="c in preflightChecks" :key="c.id">
              <template #prepend>
                <v-icon
                  :icon="c.status === 'ok' ? 'mdi-check-circle' : c.status === 'warn' ? 'mdi-alert-circle' : 'mdi-close-circle'"
                  :color="c.status === 'ok' ? 'success' : c.status === 'warn' ? 'warning' : 'error'"
                />
              </template>
              <v-list-item-title class="font-weight-medium">{{ c.title }}</v-list-item-title>
              <v-list-item-subtitle>
                {{ c.detail }}
                <div v-if="c.hint" class="text-caption text-medium-emphasis mt-1">{{ c.hint }}</div>
              </v-list-item-subtitle>
            </v-list-item>
          </v-list>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="tonal" :loading="preflightLoading" @click="runPreflight">{{ tr('preflightRerun') }}</v-btn>
          <v-btn variant="text" @click="preflightDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Speed Test Dialog -->
    <v-dialog v-model="speedDialog" max-width="680">
      <v-card rounded="lg">
        <v-card-title>{{ tr('speedTestTitle') }}</v-card-title>
        <v-divider />
        <v-card-text>
          <div class="text-caption text-medium-emphasis mb-3">{{ tr('speedTestHint') }}</div>
          <div class="d-flex ga-2 mb-3">
            <v-text-field v-model="probeKeyword" :label="tr('probeKeyword')" variant="outlined" density="compact" hide-details />
            <v-btn color="primary" :loading="speedLoading" @click="runSpeedTest">{{ tr('runSpeedTest') }}</v-btn>
          </div>
          <v-table v-if="speedResults.length > 0" density="compact">
            <thead>
              <tr>
                <th>Indexer</th>
                <th class="text-center">Status</th>
                <th class="text-right">Count</th>
                <th class="text-right">Latency</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in speedResults" :key="s.id">
                <td>{{ s.name }}</td>
                <td class="text-center">
                  <v-chip size="x-small" :color="s.ok ? 'success' : 'error'" variant="tonal">
                    {{ s.ok ? 'OK' : s.error || 'ERR' }}
                  </v-chip>
                </td>
                <td class="text-right">{{ s.count }}</td>
                <td class="text-right">{{ s.ms }} ms</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-card-actions>
          <v-btn v-if="speedResults.some((x) => x.ok)" color="success" variant="tonal" @click="applyHealthyIndexers">
            {{ tr('applyHealthy') }}
          </v-btn>
          <v-btn v-if="speedResults.some((x) => x.ok)" color="primary" variant="tonal" @click="saveHealthyIndexers">
            {{ tr('saveHealthyBtn') }}
          </v-btn>
          <v-spacer />
          <v-btn variant="text" @click="speedDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- 3-Step Setup Wizard Dialog -->
    <v-dialog v-model="wizardDialog" max-width="640">
      <v-card rounded="lg">
        <v-card-title class="d-flex align-center justify-space-between">
          <div class="d-flex align-center ga-2">
            <v-icon icon="mdi-magic-staff" color="primary" />
            <span>{{ tr('wizardTitle') }}</span>
          </div>
          <v-btn icon="mdi-close" variant="text" size="small" @click="wizardDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text>
          <div class="d-flex flex-wrap ga-2 mb-4">
            <v-chip size="small" :color="wizardStep === 1 ? 'primary' : wizardStep > 1 ? 'success' : undefined" :variant="wizardStep === 1 ? 'flat' : 'tonal'">
              {{ tr('wizardStep1') }}
            </v-chip>
            <v-chip size="small" :color="wizardStep === 2 ? 'primary' : wizardStep > 2 ? 'success' : undefined" :variant="wizardStep === 2 ? 'flat' : 'tonal'">
              {{ tr('wizardStep2') }}
            </v-chip>
            <v-chip size="small" :color="wizardStep === 3 ? 'primary' : undefined" :variant="wizardStep === 3 ? 'flat' : 'tonal'">
              {{ tr('wizardStep3') }}
            </v-chip>
          </div>

          <div v-if="wizardStep === 1">
            <div class="text-body-2 text-medium-emphasis mb-3">{{ tr('wizardStep1Desc') }}</div>
            <v-select v-model="cfgForm.indexer_backend" :items="backendItems" :label="tr('configIndexerBackend')" variant="outlined" density="comfortable" class="mb-2" />
            <template v-if="cfgForm.indexer_backend === 'jackett'">
              <div class="mb-2">
                <v-btn size="x-small" variant="tonal" prepend-icon="mdi-flash" @click="cfgForm.jackett_host = 'http://jackett:9117'">
                  {{ tr('wizardFillJackett') }}
                </v-btn>
              </div>
              <v-text-field v-model="cfgForm.jackett_host" label="Jackett URL" placeholder="http://jackett:9117" variant="outlined" density="comfortable" class="mb-2" />
              <v-text-field v-model="cfgForm.jackett_api_key" label="Jackett API Key" type="password" :placeholder="tr('apiKeyPlaceholder')" variant="outlined" density="comfortable" />
            </template>
            <template v-else>
              <div class="mb-2">
                <v-btn size="x-small" variant="tonal" prepend-icon="mdi-flash" @click="cfgForm.prowlarr_host = 'http://prowlarr:9696'">
                  {{ tr('wizardFillProwlarr') }}
                </v-btn>
              </div>
              <v-text-field v-model="cfgForm.prowlarr_host" label="Prowlarr URL" placeholder="http://prowlarr:9696" variant="outlined" density="comfortable" class="mb-2" />
              <v-text-field v-model="cfgForm.prowlarr_api_key" label="Prowlarr API Key" type="password" :placeholder="tr('apiKeyPlaceholder')" variant="outlined" density="comfortable" />
            </template>
          </div>

          <div v-else-if="wizardStep === 2">
            <div class="text-body-2 text-medium-emphasis mb-3">{{ tr('wizardStep2Desc') }}</div>
            <v-select v-model="cfgForm.downloader_name" :items="downloaderSelectItems" item-title="title" item-value="value" :label="tr('dlInstance')" variant="outlined" density="comfortable" class="mb-2" />
            <v-text-field v-model="cfgForm.default_save_path" :label="tr('savePath')" placeholder="/downloads/direct" variant="outlined" density="comfortable" class="mb-2" />
            <v-text-field v-model="cfgForm.default_tag" :label="tr('tagLabel')" variant="outlined" density="comfortable" class="mb-2" />
            <v-switch v-model="cfgForm.auto_remove_completed" :label="tr('configAutoRemove')" color="teal" density="compact" hide-details />
          </div>

          <div v-else>
            <div class="text-body-2 text-medium-emphasis mb-3">{{ tr('wizardStep3Desc') }}</div>
            <v-btn color="primary" variant="flat" prepend-icon="mdi-shield-check" :loading="savingConfig || preflightLoading" class="mb-3" @click="wizardSaveAndCheck">
              {{ tr('wizardSaveCheck') }}
            </v-btn>
            <v-list v-if="preflightChecks.length > 0" lines="two" density="compact">
              <v-list-item v-for="c in preflightChecks" :key="c.id">
                <template #prepend>
                  <v-icon
                    :icon="c.status === 'ok' ? 'mdi-check-circle' : c.status === 'warn' ? 'mdi-alert-circle' : 'mdi-close-circle'"
                    :color="c.status === 'ok' ? 'success' : c.status === 'warn' ? 'warning' : 'error'"
                  />
                </template>
                <v-list-item-title class="font-weight-medium">{{ c.title }}</v-list-item-title>
                <v-list-item-subtitle>
                  {{ c.detail }}
                  <div v-if="c.hint" class="text-caption text-medium-emphasis mt-1">{{ c.hint }}</div>
                </v-list-item-subtitle>
              </v-list-item>
            </v-list>
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions>
          <v-btn v-if="wizardStep > 1" variant="text" @click="wizardStep -= 1">{{ tr('wizardBack') }}</v-btn>
          <v-spacer />
          <v-btn v-if="wizardStep < 3" color="primary" variant="flat" @click="wizardStep += 1">{{ tr('wizardNext') }}</v-btn>
          <v-btn v-else color="success" variant="flat" @click="finishWizard">{{ tr('wizardDone') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3000">
      {{ snackbar.text }}
    </v-snackbar>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { decryptEnvelope, encryptEnvelope } from '../utils/e2ee.js'
import { detectLocale, saveLocale, t } from '../utils/i18n.js'

const props = defineProps({
  api: { type: Object, required: true },
  pluginId: { type: String, default: 'DirectResourceSearch' },
})

const locale = ref(detectLocale())
const tr = (key) => t(locale.value, key)
function toggleLocale() {
  locale.value = locale.value === 'zh' ? 'en' : 'zh'
  saveLocale(locale.value)
}

function safeHttpUrl(raw) {
  const s = String(raw || '').trim()
  return s.startsWith('http://') || s.startsWith('https://') ? s : ''
}

const basePath = computed(() => `plugin/${props.pluginId}`)

const activeTab = ref('search')
const e2eePubKey = ref('')
const e2eeKeyId = ref('')
const e2eeActive = computed(() => Boolean(e2eePubKey.value))

const status = reactive({
  enabled: false,
  version: '',
  indexer_backend: 'jackett',
  indexer_configured: false,
  indexers: [],
  default_indexers: [],
  default_save_path: '/downloads/direct',
  preset_save_paths: [],
  downloaders: [],
  active_downloader: '',
  default_tag: 'DIRECT',
  default_seeding_limit: 0,
  auto_remove_completed: true,
  prefer_chinese_default: true,
  default_sort: 'seeders',
  downloader_ok: false,
})

const keyword = ref('')
const category = ref('all')
const sortBy = ref('seeders')
const minSeeders = ref(0)
const preferChinese = ref(true)
const selectedIndexers = ref([])
const showIndexers = ref(false)
const searching = ref(false)
const results = ref([])
const searchMeta = ref(null)
const localFilter = ref('')
const fileTypeFilter = ref('all')
const onlyChinese = ref(false)

const availableDirs = ref([])
const tasks = ref([])
const transfer = reactive({ dl_speed: 0, dl_speed_text: '0 B/s', up_speed: 0, up_speed_text: '0 B/s' })
const selectedDownloader = ref('')
const taskTagFilter = ref('ALL')
const loadingTasks = ref(false)
const cleaning = ref(false)
const autoRefreshTasks = ref(false)
let refreshTimer = null

const downloadDialog = ref(false)
const downloadTarget = ref(null)
const submittingDownload = ref(false)
const downloadForm = reactive({
  downloader: '',
  save_path: '/downloads/direct',
  tag: 'DIRECT',
  seeding_time_limit: 0,
  paused: false,
  sequential: false,
})

const deleteConfirmDialog = ref(false)
const deleteConfirmTask = ref(null)

const filesDialog = ref(false)
const taskFiles = ref([])

const preflightDialog = ref(false)
const preflightLoading = ref(false)
const preflightChecks = ref([])

const speedDialog = ref(false)
const speedLoading = ref(false)
const probeKeyword = ref('ubuntu')
const speedResults = ref([])

const wizardDialog = ref(false)
const wizardStep = ref(1)

const savingConfig = ref(false)
const syncingSources = ref(false)
const backendItems = [
  { title: 'Jackett (Torznab)', value: 'jackett' },
  { title: 'Prowlarr (API v1)', value: 'prowlarr' },
]
const cfgForm = reactive({
  enabled: true,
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
  available_downloaders: [],
})
const cfgPresetPathsText = ref('/downloads/direct')
const cfgDefaultIdxText = ref('')
const cfgExcludedIdxText = ref('')

const downloaderSelectItems = computed(() => {
  const items = [{ title: locale.value === 'zh' ? '自动（使用系统默认）' : 'Auto (system default)', value: '' }]
  for (const d of cfgForm.available_downloaders || status.downloaders || []) {
    items.push({ title: `${d.name} (${d.type})`, value: d.name })
  }
  return items
})

const snackbar = reactive({ show: false, text: '', color: 'info' })
function toast(text, color = 'info') {
  snackbar.text = text
  snackbar.color = color
  snackbar.show = true
}

const sortOptions = computed(() => [
  { title: tr('sortSeeders'), value: 'seeders' },
  { title: tr('sortSize'), value: 'size' },
  { title: tr('sortDate'), value: 'pubdate' },
])

const categories = computed(() => [
  { title: tr('catAll'), value: 'all' },
  { title: tr('catSoftware'), value: 'software' },
  { title: tr('catGames'), value: 'games' },
  { title: tr('catBooks'), value: 'books' },
  { title: tr('catAudio'), value: 'audio' },
  { title: tr('catMovies'), value: 'movies' },
  { title: tr('catTv'), value: 'tv' },
  { title: tr('catAnime'), value: 'anime' },
])

const taskTagOptions = computed(() => [
  { title: tr('allTags'), value: 'ALL' },
  { title: status.default_tag || 'DIRECT', value: status.default_tag || 'DIRECT' },
])

function fileTypeLabel(code) {
  const map = {
    video: 'typeVideo',
    comic: 'typeComic',
    ebook: 'typeEbook',
    audio: 'typeAudio',
    software: 'typeSoftware',
    game: 'typeGame',
    archive: 'typeArchive',
    other: 'typeOther',
  }
  return tr(map[code] || 'typeOther')
}

function fileTypeColor(code) {
  const map = { video: 'indigo', comic: 'deep-orange', ebook: 'brown', audio: 'purple', software: 'teal', game: 'pink', archive: 'blue-grey' }
  return map[code] || 'default'
}

const chineseCount = computed(() => results.value.filter((x) => x.is_chinese).length)

const availableFileTypes = computed(() => {
  const counts = {}
  for (const r of results.value) {
    const code = r.file_type || 'other'
    counts[code] = (counts[code] || 0) + 1
  }
  const items = [{ code: 'all', label: tr('allTypes'), count: results.value.length, color: 'primary' }]
  for (const [code, count] of Object.entries(counts)) {
    items.push({ code, label: fileTypeLabel(code), count, color: fileTypeColor(code) })
  }
  return items
})

const filteredResults = computed(() => {
  const kw = (localFilter.value || '').trim().toLowerCase()
  return results.value.filter((item) => {
    if (onlyChinese.value && !item.is_chinese) return false
    if (fileTypeFilter.value !== 'all' && item.file_type !== fileTypeFilter.value) return false
    if (kw && !item.title.toLowerCase().includes(kw) && !(item.sites || []).some((s) => s.toLowerCase().includes(kw))) {
      return false
    }
    return true
  })
})

function splitList(text) {
  return String(text || '')
    .split(/[\r\n,]+/)
    .map((x) => x.trim())
    .filter(Boolean)
}

function toggleIndexer(id) {
  const idx = selectedIndexers.value.indexOf(id)
  if (idx >= 0) selectedIndexers.value.splice(idx, 1)
  else selectedIndexers.value.push(id)
}

function selectAllIndexers() {
  selectedIndexers.value = status.indexers.map((x) => x.id)
}

async function fetchPubKey() {
  try {
    const res = await props.api.get(`${basePath.value}/crypto/pubkey`)
    const data = res?.data || res
    if (data?.enabled && data?.pubkey) {
      e2eePubKey.value = data.pubkey
      e2eeKeyId.value = data.key_id || ''
    } else {
      e2eePubKey.value = ''
      e2eeKeyId.value = ''
    }
  } catch {
    e2eePubKey.value = ''
  }
}

async function postEncrypted(endpoint, payload) {
  if (!e2eePubKey.value) {
    return await props.api.post(`${basePath.value}/${endpoint}`, payload)
  }
  const { sessionKey, envelope } = encryptEnvelope(e2eePubKey.value, payload)
  const raw = await props.api.post(`${basePath.value}/${endpoint}`, envelope)
  return decryptEnvelope(sessionKey, raw)
}

async function loadStatus() {
  try {
    const res = await props.api.get(`${basePath.value}/status`)
    const data = res?.data || res
    if (data && typeof data === 'object') {
      Object.assign(status, data)
      selectedIndexers.value = [...(data.default_indexers || [])]
      selectedDownloader.value = data.active_downloader || ''
      preferChinese.value = data.prefer_chinese_default !== false
      sortBy.value = data.default_sort || 'seeders'
      downloadForm.save_path = data.default_save_path || '/downloads/direct'
      downloadForm.tag = data.default_tag || 'DIRECT'
      downloadForm.seeding_time_limit = data.default_seeding_limit ?? 0
      downloadForm.downloader = data.active_downloader || ''
    }
  } catch (e) {
    toast(String(e?.message || e), 'error')
  }
}

async function loadConfig() {
  try {
    const res = await props.api.get(`${basePath.value}/config`)
    const data = res?.data || res
    if (data && typeof data === 'object') {
      Object.assign(cfgForm, data)
      cfgPresetPathsText.value = Array.isArray(data.preset_save_paths)
        ? data.preset_save_paths.join('\n')
        : String(data.default_save_path || '/downloads/direct')
      cfgDefaultIdxText.value = Array.isArray(data.default_indexers) ? data.default_indexers.join(', ') : ''
      cfgExcludedIdxText.value = Array.isArray(data.excluded_indexers) ? data.excluded_indexers.join(', ') : ''
    }
  } catch (e) {
    toast(String(e?.message || e), 'error')
  }
}

async function syncSources() {
  syncingSources.value = true
  try {
    await fetchPubKey()
    await Promise.all([loadStatus(), loadConfig(), loadDirs()])
    toast(
      `${tr('syncSourcesDone')}: ${status.indexers.length} ${tr('indexersUnit')} / ${(status.downloaders || []).length} DL`,
      'success'
    )
  } finally {
    syncingSources.value = false
  }
}

async function saveConfig() {
  savingConfig.value = true
  try {
    const payload = {
      ...cfgForm,
      preset_save_paths: splitList(cfgPresetPathsText.value),
      default_indexers: splitList(cfgDefaultIdxText.value),
      excluded_indexers: splitList(cfgExcludedIdxText.value),
    }
    const res = await postEncrypted('config', payload)
    if (res?.success) {
      toast(res.message || tr('settingsSaved'), 'success')
      await fetchPubKey()
      await Promise.all([loadStatus(), loadConfig(), loadDirs()])
    } else {
      toast(res?.message || 'Save failed', 'error')
    }
  } catch (e) {
    toast(String(e?.message || e), 'error')
  } finally {
    savingConfig.value = false
  }
}

async function loadDirs() {
  try {
    const res = await props.api.get(`${basePath.value}/dirs`)
    const data = res?.data || res
    availableDirs.value = data?.dirs || [status.default_save_path]
  } catch {
    availableDirs.value = [status.default_save_path]
  }
}

function runSampleSearch(sample) {
  keyword.value = sample
  doSearch()
}

async function doSearch() {
  if (!keyword.value || !keyword.value.trim()) return
  searching.value = true
  fileTypeFilter.value = 'all'
  try {
    const res = await postEncrypted('search', {
      keyword: keyword.value.trim(),
      category: category.value,
      indexers: selectedIndexers.value,
      min_seeders: Number(minSeeders.value || 0),
      sort_by: sortBy.value,
      prefer_chinese: preferChinese.value,
    })
    if (res?.code === 'e2ee_decrypt_failed') {
      await fetchPubKey()
      toast(res.message, 'warning')
      return
    }
    if (!res?.success) {
      toast(res?.message || 'Search failed', 'error')
      return
    }
    results.value = res.results || []
    searchMeta.value = {
      keyword: res.keyword,
      raw_count: res.raw_count || 0,
      elapsed_ms: res.elapsed_ms || 0,
      stats: res.stats || [],
    }
  } catch (e) {
    toast(String(e?.message || e), 'error')
  } finally {
    searching.value = false
  }
}

function openDownloadDialog(item) {
  downloadTarget.value = item
  downloadForm.downloader = selectedDownloader.value || status.active_downloader || ''
  downloadForm.save_path = status.default_save_path || '/downloads/direct'
  downloadForm.tag = status.default_tag || 'DIRECT'
  downloadForm.seeding_time_limit = status.default_seeding_limit ?? 0
  downloadDialog.value = true
}

async function submitDownload() {
  if (!downloadTarget.value) return
  submittingDownload.value = true
  try {
    const res = await postEncrypted('download', {
      url: downloadTarget.value.download_url,
      downloader: downloadForm.downloader,
      save_path: downloadForm.save_path,
      tag: downloadForm.tag,
      seeding_time_limit: Number(downloadForm.seeding_time_limit ?? 0),
      paused: downloadForm.paused,
      sequential: downloadForm.sequential,
    })
    if (res?.success) {
      toast(res.message || 'OK', 'success')
      downloadDialog.value = false
      await fetchTasks()
    } else {
      toast(res?.message || 'Failed', 'error')
    }
  } catch (e) {
    toast(String(e?.message || e), 'error')
  } finally {
    submittingDownload.value = false
  }
}

async function fetchTasks() {
  loadingTasks.value = true
  try {
    const q = new URLSearchParams({ tag: taskTagFilter.value || 'ALL' })
    if (selectedDownloader.value) q.set('downloader', selectedDownloader.value)
    const res = await props.api.get(`${basePath.value}/downloader/tasks?${q.toString()}`)
    const data = res?.data || res
    if (data?.items) {
      tasks.value = data.items
      if (data.transfer) Object.assign(transfer, data.transfer)
    }
  } catch (e) {
    toast(String(e?.message || e), 'error')
  } finally {
    loadingTasks.value = false
  }
}

function openDeleteConfirm(task) {
  deleteConfirmTask.value = task
  deleteConfirmDialog.value = true
}

async function confirmDeleteWithFiles() {
  if (!deleteConfirmTask.value) return
  const hash = deleteConfirmTask.value.hash
  deleteConfirmDialog.value = false
  await taskAction('delete', hash, true, true)
}

async function taskAction(action, hash, deleteFiles = false, confirmDeleteFiles = false) {
  try {
    const res = await props.api.post(`${basePath.value}/downloader/action`, {
      action,
      hashes: [hash],
      delete_files: deleteFiles,
      confirm_delete_files: confirmDeleteFiles,
      downloader: selectedDownloader.value || undefined,
    })
    toast(res?.message || 'OK', res?.success ? 'success' : 'error')
    await fetchTasks()
  } catch (e) {
    toast(String(e?.message || e), 'error')
  }
}

async function cleanupCompleted() {
  cleaning.value = true
  try {
    const res = await props.api.post(`${basePath.value}/downloader/cleanup-completed`, {})
    toast(res?.message || 'OK', res?.success ? 'success' : 'error')
    await fetchTasks()
  } catch (e) {
    toast(String(e?.message || e), 'error')
  } finally {
    cleaning.value = false
  }
}

async function openFilesDialog(task) {
  filesDialog.value = true
  taskFiles.value = []
  try {
    const q = new URLSearchParams({ hash: task.hash })
    if (selectedDownloader.value) q.set('downloader', selectedDownloader.value)
    const res = await props.api.get(`${basePath.value}/downloader/files?${q.toString()}`)
    const data = res?.data || res
    taskFiles.value = data?.items || []
  } catch (e) {
    toast(String(e?.message || e), 'error')
  }
}

async function openPreflight() {
  preflightDialog.value = true
  await runPreflight()
}

function openWizard() {
  wizardStep.value = 1
  loadConfig()
  wizardDialog.value = true
}

async function wizardSaveAndCheck() {
  await saveConfig()
  await runPreflight()
}

function finishWizard() {
  wizardDialog.value = false
  activeTab.value = 'search'
}

async function runPreflight() {
  preflightLoading.value = true
  try {
    const res = await props.api.get(`${basePath.value}/preflight`)
    const data = res?.data || res
    preflightChecks.value = data?.checks || []
  } catch (e) {
    toast(String(e?.message || e), 'error')
  } finally {
    preflightLoading.value = false
  }
}

function openSpeedTest() {
  speedDialog.value = true
}

async function runSpeedTest() {
  speedLoading.value = true
  try {
    const res = await props.api.post(`${basePath.value}/indexers/benchmark`, { keyword: probeKeyword.value || 'ubuntu' })
    const data = res?.data || res
    speedResults.value = data?.stats || []
  } catch (e) {
    toast(String(e?.message || e), 'error')
  } finally {
    speedLoading.value = false
  }
}

function applyHealthyIndexers() {
  selectedIndexers.value = speedResults.value.filter((x) => x.ok).map((x) => x.id)
  speedDialog.value = false
  toast(`${tr('selectedIndexers')} ${selectedIndexers.value.length} ${tr('indexersUnit')}`, 'success')
}

async function saveHealthyIndexers() {
  const unhealthy = speedResults.value.filter((x) => !x.ok).map((x) => x.id)
  cfgExcludedIdxText.value = unhealthy.join(', ')
  speedDialog.value = false
  await saveConfig()
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text)
    toast(tr('copied'), 'success')
  } catch {
    toast(tr('copyFailed'), 'error')
  }
}

function syncRefreshTimer() {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
  if (autoRefreshTasks.value && activeTab.value === 'tasks') {
    refreshTimer = setInterval(() => {
      if (!loadingTasks.value) fetchTasks()
    }, 5000)
  }
}

watch([autoRefreshTasks, activeTab], () => {
  syncRefreshTimer()
  if (activeTab.value === 'settings') loadConfig()
})

onMounted(async () => {
  await Promise.all([fetchPubKey(), loadStatus()])
  await Promise.all([loadDirs(), fetchTasks(), loadConfig()])
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
})
</script>
