<template>
  <div ref="rootEl" class="drs-root" :class="{ 'drs-is-phone': isPhone, 'drs-is-compact': isCompact }">
    <!-- Header Card -->
    <v-card class="drs-section mb-3" rounded="lg" elevation="1">
      <v-card-text class="drs-header">
        <div class="drs-header-top">
          <div class="drs-brand">
            <v-avatar color="primary" variant="tonal" :size="isPhone ? 36 : 40" class="flex-shrink-0">
              <v-icon icon="mdi-magnify" :size="isPhone ? 20 : 24" aria-hidden="true" />
            </v-avatar>
            <div class="drs-brand-text">
              <div class="drs-title font-weight-bold">{{ tr('appTitle') }}</div>
              <div v-if="!isPhone" class="text-caption text-medium-emphasis drs-subtitle">
                {{ tr('appSubtitle') }}
              </div>
            </div>
          </div>

          <div class="drs-header-actions">
            <v-btn
              size="small"
              variant="tonal"
              color="info"
              prepend-icon="mdi-shield-check"
              :aria-label="tr('envCheck')"
              class="drs-tap-btn"
              @click="openPreflight"
            >
              {{ isPhone ? tr('envCheckShort') : tr('envCheck') }}
            </v-btn>
            <v-btn
              size="small"
              variant="tonal"
              prepend-icon="mdi-speedometer"
              :aria-label="tr('speedTest')"
              class="drs-tap-btn"
              @click="openSpeedTest"
            >
              {{ isPhone ? tr('speedTestShort') : tr('speedTest') }}
            </v-btn>
            <v-btn
              size="small"
              variant="outlined"
              :aria-label="locale === 'zh' ? 'Switch to English' : '切换中文'"
              class="drs-tap-btn drs-lang-btn"
              @click="toggleLocale"
            >
              {{ locale === 'zh' ? 'EN' : '中文' }}
            </v-btn>
          </div>
        </div>

        <div class="drs-status-row">
          <v-chip
            size="small"
            :color="e2eeActive ? 'success' : 'warning'"
            variant="tonal"
            :prepend-icon="e2eeActive ? 'mdi-lock-check' : 'mdi-lock-open-outline'"
            :title="e2eeActive ? `X25519 + ChaCha20-Poly1305 · ${e2eeKeyId}` : ''"
          >
            {{ isPhone ? (e2eeActive ? 'E2EE' : 'HTTP') : (e2eeActive ? tr('e2eeOn') : tr('e2eeOff')) }}
          </v-chip>
          <v-chip
            size="small"
            :color="status.indexer_configured ? 'success' : 'error'"
            variant="tonal"
            prepend-icon="mdi-radar"
          >
            {{ (status.indexer_backend || 'jackett').toUpperCase() }} {{ status.indexers.length }} {{ tr('indexersUnit') }}
          </v-chip>
          <v-chip
            size="small"
            :color="status.downloader_ok ? 'success' : 'error'"
            variant="tonal"
            prepend-icon="mdi-download-network"
          >
            {{ status.active_downloader || 'DL' }} {{ status.downloader_ok ? tr('downloaderOk') : tr('downloaderErr') }}
          </v-chip>
        </div>
      </v-card-text>

      <v-divider />

      <v-tabs
        v-model="activeTab"
        color="primary"
        :grow="isPhone"
        density="comfortable"
        class="drs-tabs"
      >
        <v-tab value="search" class="drs-tab-item">
          <v-icon v-if="!isNarrowPhone" icon="mdi-magnify" size="18" class="mr-1" aria-hidden="true" />
          <span>{{ tr('tabSearch') }}</span>
        </v-tab>
        <v-tab value="tasks" class="drs-tab-item">
          <v-icon v-if="!isNarrowPhone" icon="mdi-download-multiple" size="18" class="mr-1" aria-hidden="true" />
          <span>{{ tr('tabTasks') }}</span>
          <v-badge v-if="tasks.length > 0" :content="tasks.length" color="primary" inline class="ml-1" />
        </v-tab>
        <v-tab value="settings" class="drs-tab-item">
          <v-icon v-if="!isNarrowPhone" icon="mdi-cog-outline" size="18" class="mr-1" aria-hidden="true" />
          <span>{{ tr('tabSettings') }}</span>
        </v-tab>
      </v-tabs>
    </v-card>

    <!-- Tab 1: Search -->
    <div v-show="activeTab === 'search'" class="drs-tab-panel">
      <!-- Search Controls -->
      <v-card class="drs-section mb-3" rounded="lg" elevation="1">
        <v-card-text class="drs-card-pad">
          <div class="drs-search-bar">
            <v-text-field
              v-model="keyword"
              :placeholder="isPhone ? tr('searchPlaceholder') : tr('searchPlaceholderLong')"
              :aria-label="tr('searchAriaLabel')"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="default"
              single-line
              clearable
              hide-details
              inputmode="search"
              enterkeyhint="search"
              class="drs-search-input"
              @keyup.enter="doSearch"
            />
            <div class="drs-search-params">
              <v-select
                v-model="sortBy"
                :items="sortOptions"
                item-title="title"
                item-value="value"
                :label="tr('sortLabel')"
                variant="outlined"
                density="comfortable"
                hide-details
                class="drs-param-field"
              />
              <v-text-field
                v-model.number="minSeeders"
                :label="tr('minSeeders')"
                type="number"
                inputmode="numeric"
                min="0"
                variant="outlined"
                density="comfortable"
                hide-details
                class="drs-param-field"
              />
            </div>
            <v-btn
              color="primary"
              size="large"
              min-height="48"
              :loading="searching"
              prepend-icon="mdi-magnify"
              class="drs-search-btn"
              @click="doSearch"
            >
              {{ tr('searchBtn') }}
            </v-btn>
          </div>

          <!-- Category & Chinese First -->
          <div class="drs-filter-row mt-3">
            <div class="drs-category-strip" role="group" :aria-label="tr('categoryLabel')">
              <v-chip-group v-model="category" selected-class="text-primary" mandatory class="drs-chip-group">
                <v-chip
                  v-for="c in categories"
                  :key="c.value"
                  :value="c.value"
                  size="small"
                  filter
                  variant="tonal"
                  class="drs-chip-tap"
                >
                  {{ c.title }}
                </v-chip>
              </v-chip-group>
            </div>
            <v-switch
              v-model="preferChinese"
              :label="tr('preferChinese')"
              color="success"
              density="compact"
              hide-details
              class="flex-grow-0 flex-shrink-0"
            />
          </div>

          <!-- Indexer Picker & Local Filter -->
          <div class="drs-secondary-row mt-2">
            <div class="d-flex flex-wrap align-center ga-2">
              <v-btn
                size="small"
                variant="tonal"
                prepend-icon="mdi-tune"
                class="drs-tap-btn"
                @click="showIndexers = !showIndexers"
              >
                {{ tr('selectedIndexers') }} {{ selectedIndexers.length }} {{ tr('indexersUnit') }}
              </v-btn>
              <v-btn v-if="showIndexers" size="small" variant="text" class="drs-tap-btn" @click="selectAllIndexers">
                {{ tr('selectAll') }}
              </v-btn>
              <v-btn v-if="showIndexers" size="small" variant="text" class="drs-tap-btn" @click="selectedIndexers = []">
                {{ tr('selectNone') }}
              </v-btn>
            </div>
            <v-text-field
              v-if="results.length > 0"
              v-model="localFilter"
              :placeholder="tr('localFilterPlaceholder')"
              :aria-label="tr('localFilterPlaceholder')"
              prepend-inner-icon="mdi-filter-outline"
              variant="outlined"
              density="compact"
              clearable
              hide-details
              class="drs-local-filter"
            />
          </div>

          <v-expand-transition>
            <div v-if="showIndexers" class="drs-indexer-drawer mt-3 pt-3">
              <div class="d-flex flex-wrap ga-2">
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
      <v-card v-if="searchMeta" class="drs-section mb-3" rounded="lg" variant="tonal">
        <v-card-text class="drs-meta-bar">
          <div class="text-body-2 drs-meta-text">
            <strong>{{ searchMeta.keyword }}</strong> ·
            {{ tr('hitSummary') }} <strong class="drs-mono">{{ searchMeta.raw_count }}</strong> ·
            {{ tr('dedupSummary') }} <strong class="drs-mono">{{ filteredResults.length }}</strong> ·
            {{ tr('elapsedSummary') }} <strong class="drs-mono">{{ (searchMeta.elapsed_ms / 1000).toFixed(1) }}s</strong>
          </div>
          <div v-if="!isPhone" class="d-flex flex-wrap ga-1">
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
          <v-btn
            v-else
            size="small"
            variant="text"
            :append-icon="showStatsDetail ? 'mdi-chevron-up' : 'mdi-chevron-down'"
            @click="showStatsDetail = !showStatsDetail"
          >
            {{ tr('expandStats') }} ({{ searchMeta.stats.length }})
          </v-btn>
        </v-card-text>
        <v-expand-transition>
          <div v-if="isPhone && showStatsDetail" class="px-3 pb-3 d-flex flex-wrap ga-1">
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
        </v-expand-transition>
      </v-card>

      <!-- File type & CN filters -->
      <v-card v-if="results.length > 0" class="drs-section mb-3" rounded="lg" elevation="1">
        <v-card-text class="drs-filter-row drs-card-pad-sm">
          <div class="d-flex flex-wrap align-center ga-2">
            <span class="text-caption text-medium-emphasis">{{ tr('typeLabel') }}</span>
            <v-chip
              v-for="ft in availableFileTypes"
              :key="ft.code"
              size="small"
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
            class="flex-shrink-0"
            @click="onlyChinese = !onlyChinese"
          >
            {{ tr('onlyChinese') }} ({{ chineseCount }})
          </v-chip>
        </v-card-text>
      </v-card>

      <!-- Results: Loading / Compact 2-Row Cards / Wide Desktop Table / Empty -->
      <v-card class="drs-section" rounded="lg" elevation="1">
        <v-progress-linear v-if="searching" indeterminate color="primary" />

        <!-- Compact / H5 Mode: Two-Row Cards (Row 1 = Content, Row 2 = Actions) -->
        <div v-if="filteredResults.length > 0 && isCompact" class="drs-card-list" role="region" :aria-label="tr('resultsRegionLabel')">
          <article
            v-for="(item, i) in filteredResults"
            :key="item.infohash || (item.indexer_id + '-' + i)"
            class="drs-item-card"
          >
            <!-- Row 1: Data Content -->
            <div class="drs-item-content">
              <div class="drs-item-title">{{ item.title }}</div>
              <div class="drs-item-metrics drs-mono">
                <span class="drs-metric-size">{{ item.size_text }}</span>
                <v-chip
                  size="x-small"
                  :color="item.seeders >= 20 ? 'success' : item.seeders >= 5 ? 'warning' : 'default'"
                  variant="tonal"
                  class="font-weight-bold"
                >
                  {{ item.seeders }} / {{ item.leechers }}
                </v-chip>
                <span v-if="item.pubdate" class="text-caption text-medium-emphasis">{{ item.pubdate }}</span>
              </div>
              <div class="d-flex flex-wrap ga-1 mt-2">
                <v-chip v-if="item.is_chinese" size="x-small" color="success" variant="flat">{{ tr('badgeChinese') }}</v-chip>
                <v-chip
                  v-if="item.file_type && item.file_type !== 'other'"
                  size="x-small"
                  :color="fileTypeColor(item.file_type)"
                  variant="tonal"
                >
                  {{ fileTypeLabel(item.file_type) }}
                </v-chip>
                <v-chip v-for="site in item.sites" :key="site" size="x-small" color="primary" variant="tonal">{{ site }}</v-chip>
                <v-chip size="x-small" variant="outlined">{{ item.is_magnet ? tr('badgeMagnet') : tr('badgeTorrent') }}</v-chip>
              </div>
            </div>

            <!-- Row 2: Action Bar (Full-Width Thumb Zone) -->
            <div class="drs-item-actions">
              <v-btn
                color="primary"
                variant="flat"
                prepend-icon="mdi-download"
                class="drs-primary-action"
                @click="openDownloadDialog(item)"
              >
                {{ tr('btnDownload') }}
              </v-btn>
              <v-btn
                v-if="item.magnet || item.download_url"
                icon="mdi-content-copy"
                variant="tonal"
                :aria-label="tr('btnCopy')"
                class="drs-icon-action"
                @click="copyText(item.magnet || item.download_url)"
              />
              <v-btn
                v-if="safeHttpUrl(item.details_url)"
                icon="mdi-open-in-new"
                variant="tonal"
                :aria-label="tr('btnOpen')"
                :href="safeHttpUrl(item.details_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="drs-icon-action"
              />
            </div>
          </article>
        </div>

        <!-- Desktop Mode: Sticky Semantic Table -->
        <div
          v-else-if="filteredResults.length > 0"
          class="drs-table-wrap"
          tabindex="0"
          role="region"
          :aria-label="tr('resultsRegionLabel')"
        >
          <table class="drs-table">
            <thead>
              <tr>
                <th>{{ tr('colTitle') }}</th>
                <th class="text-right" style="width: 112px;">{{ tr('colSize') }}</th>
                <th class="text-center" style="width: 112px;">{{ tr('colPeers') }}</th>
                <th style="width: 140px;">{{ tr('colDate') }}</th>
                <th class="text-right" style="width: 185px;">{{ tr('colActions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(item, i) in filteredResults" :key="item.infohash || (item.indexer_id + '-' + i)">
                <td class="py-3">
                  <div class="text-body-2 font-weight-medium drs-item-title-desktop">{{ item.title }}</div>
                  <div class="d-flex flex-wrap ga-1 mt-1">
                    <v-chip v-if="item.is_chinese" size="x-small" color="success" variant="flat">{{ tr('badgeChinese') }}</v-chip>
                    <v-chip v-if="item.file_type && item.file_type !== 'other'" size="x-small" :color="fileTypeColor(item.file_type)" variant="tonal">
                      {{ fileTypeLabel(item.file_type) }}
                    </v-chip>
                    <v-chip v-for="site in item.sites" :key="site" size="x-small" color="primary" variant="tonal">{{ site }}</v-chip>
                    <v-chip size="x-small" variant="outlined">{{ item.is_magnet ? tr('badgeMagnet') : tr('badgeTorrent') }}</v-chip>
                  </div>
                </td>
                <td class="text-right text-body-2 text-no-wrap drs-mono">{{ item.size_text }}</td>
                <td class="text-center text-no-wrap drs-mono">
                  <v-chip size="small" :color="item.seeders >= 20 ? 'success' : item.seeders >= 5 ? 'warning' : 'default'" variant="tonal" class="font-weight-bold">
                    {{ item.seeders }} / {{ item.leechers }}
                  </v-chip>
                </td>
                <td class="text-caption text-no-wrap drs-mono">{{ item.pubdate || '-' }}</td>
                <td class="text-right text-no-wrap">
                  <v-btn size="small" color="primary" variant="flat" prepend-icon="mdi-download" class="mr-1" @click="openDownloadDialog(item)">
                    {{ tr('btnDownload') }}
                  </v-btn>
                  <v-btn
                    v-if="item.magnet || item.download_url"
                    size="small"
                    icon="mdi-content-copy"
                    variant="text"
                    :aria-label="tr('btnCopy')"
                    @click="copyText(item.magnet || item.download_url)"
                  />
                  <v-btn
                    v-if="safeHttpUrl(item.details_url)"
                    size="small"
                    icon="mdi-open-in-new"
                    variant="text"
                    :aria-label="tr('btnOpen')"
                    :href="safeHttpUrl(item.details_url)"
                    target="_blank"
                    rel="noopener noreferrer"
                  />
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Empty State -->
        <v-card-text v-else class="text-center py-10 px-4 text-medium-emphasis">
          <v-icon :icon="searching ? 'mdi-loading' : 'mdi-database-search-outline'" size="48" class="mb-3" aria-hidden="true" />
          <div v-if="!status.indexer_configured && !searching">
            <div class="mb-4">{{ tr('notConfiguredHint') }}</div>
            <div class="d-flex justify-center ga-2 flex-wrap">
              <v-btn color="primary" variant="flat" min-height="44" prepend-icon="mdi-magic-staff" @click="openWizard">
                {{ tr('setupWizard') }}
              </v-btn>
              <v-btn variant="tonal" min-height="44" prepend-icon="mdi-cog-outline" @click="activeTab = 'settings'">
                {{ tr('goSettings') }}
              </v-btn>
            </div>
          </div>
          <div v-else-if="searching">{{ tr('searching') }}</div>
          <div v-else>
            <div class="mb-4">{{ tr('emptySearch') }}</div>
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
    <div v-show="activeTab === 'tasks'" class="drs-tab-panel">
      <v-card class="drs-section" rounded="lg" elevation="1">
        <v-card-text class="drs-card-pad">
          <div class="drs-tasks-toolbar">
            <div class="drs-tasks-filters">
              <v-select
                v-if="status.downloaders && status.downloaders.length > 0"
                v-model="selectedDownloader"
                :items="status.downloaders"
                item-title="name"
                item-value="name"
                :label="tr('dlInstance')"
                variant="outlined"
                density="comfortable"
                hide-details
                class="drs-task-select"
                @update:model-value="fetchTasks"
              />
              <v-select
                v-model="taskTagFilter"
                :items="taskTagOptions"
                item-title="title"
                item-value="value"
                :label="tr('tasksTagFilter')"
                variant="outlined"
                density="comfortable"
                hide-details
                class="drs-task-select"
                @update:model-value="fetchTasks"
              />
            </div>

            <div class="drs-tasks-controls">
              <v-chip size="small" color="info" variant="tonal" class="drs-mono">
                ↓ {{ transfer.dl_speed_text }} · ↑ {{ transfer.up_speed_text }}
              </v-chip>
              <v-switch
                v-model="autoRefreshTasks"
                :label="tr('autoRefresh')"
                color="primary"
                density="compact"
                hide-details
                class="flex-grow-0"
              />
              <div class="drs-tasks-btns">
                <v-btn
                  size="small"
                  variant="tonal"
                  color="teal"
                  prepend-icon="mdi-broom"
                  :loading="cleaning"
                  class="drs-tap-btn"
                  @click="cleanupCompleted"
                >
                  {{ tr('cleanupNow') }}
                </v-btn>
                <v-btn
                  size="small"
                  variant="tonal"
                  prepend-icon="mdi-refresh"
                  :loading="loadingTasks"
                  class="drs-tap-btn"
                  @click="fetchTasks"
                >
                  {{ tr('refresh') }}
                </v-btn>
              </div>
            </div>
          </div>
        </v-card-text>
        <v-divider />

        <!-- Compact / H5 Mode: Two-Row Task Cards -->
        <div v-if="tasks.length > 0 && isCompact" class="drs-card-list" role="region" :aria-label="tr('tasksRegionLabel')">
          <article v-for="task in tasks" :key="task.hash" class="drs-item-card">
            <!-- Row 1: Task Data -->
            <div class="drs-item-content">
              <div class="d-flex align-start justify-space-between ga-2 mb-2">
                <div class="drs-item-title flex-grow-1">{{ task.name }}</div>
                <v-chip size="x-small" variant="tonal" class="flex-shrink-0">{{ task.state }}</v-chip>
              </div>

              <div class="d-flex align-center ga-3 mb-2">
                <v-progress-linear :model-value="task.progress" color="primary" height="8" rounded class="flex-grow-1" />
                <span class="text-caption font-weight-bold drs-mono flex-shrink-0">{{ task.progress }}%</span>
              </div>

              <div class="d-flex flex-wrap align-center ga-x-3 ga-y-1 text-caption text-medium-emphasis drs-mono">
                <span>{{ task.size_text }}</span>
                <span>↓ {{ task.dlspeed_text }}</span>
                <span>↑ {{ task.upspeed_text }}</span>
              </div>
              <div class="text-caption text-medium-emphasis mt-1 drs-wrap-anywhere">
                {{ task.save_path }}
                <span v-if="task.tags"> · [{{ task.tags }}]</span>
              </div>
            </div>

            <!-- Row 2: Task Action Bar -->
            <div class="drs-task-actions">
              <v-btn icon="mdi-pause" variant="tonal" :aria-label="tr('btnPause')" class="drs-task-act-btn" @click="taskAction('pause', task.hash)" />
              <v-btn icon="mdi-play" variant="tonal" :aria-label="tr('btnResume')" class="drs-task-act-btn" @click="taskAction('resume', task.hash)" />
              <v-btn icon="mdi-bullhorn" variant="tonal" :aria-label="tr('btnReannounce')" class="drs-task-act-btn" @click="taskAction('reannounce', task.hash)" />
              <v-btn icon="mdi-file-tree" variant="tonal" :aria-label="tr('btnFiles')" class="drs-task-act-btn" @click="openFilesDialog(task)" />
              <v-btn icon="mdi-tray-remove" variant="tonal" color="warning" :aria-label="tr('btnRemoveKeep')" class="drs-task-act-btn" @click="taskAction('delete', task.hash, false)" />
              <v-btn icon="mdi-delete-forever" variant="tonal" color="error" :aria-label="tr('btnDeleteAll')" class="drs-task-act-btn" @click="openDeleteConfirm(task)" />
            </div>
          </article>
        </div>

        <!-- Desktop Mode: Sticky Semantic Table -->
        <div
          v-else-if="tasks.length > 0"
          class="drs-table-wrap"
          tabindex="0"
          role="region"
          :aria-label="tr('tasksRegionLabel')"
        >
          <table class="drs-table">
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
                <td class="py-3">
                  <div class="text-body-2 font-weight-medium drs-item-title-desktop">{{ task.name }}</div>
                  <div class="text-caption text-medium-emphasis drs-wrap-anywhere">
                    {{ task.size_text }} · {{ task.save_path }}
                    <span v-if="task.tags"> · [{{ task.tags }}]</span>
                  </div>
                </td>
                <td>
                  <v-progress-linear :model-value="task.progress" color="primary" height="8" rounded />
                  <div class="text-caption mt-1 drs-mono">{{ task.progress }}%</div>
                </td>
                <td class="text-caption drs-mono">
                  <div>↓ {{ task.dlspeed_text }}</div>
                  <div>↑ {{ task.upspeed_text }}</div>
                </td>
                <td><v-chip size="x-small" variant="tonal">{{ task.state }}</v-chip></td>
                <td class="text-right text-no-wrap">
                  <v-btn icon="mdi-pause" size="x-small" variant="text" :aria-label="tr('btnPause')" @click="taskAction('pause', task.hash)" />
                  <v-btn icon="mdi-play" size="x-small" variant="text" :aria-label="tr('btnResume')" @click="taskAction('resume', task.hash)" />
                  <v-btn icon="mdi-bullhorn" size="x-small" variant="text" :aria-label="tr('btnReannounce')" @click="taskAction('reannounce', task.hash)" />
                  <v-btn icon="mdi-file-tree" size="x-small" variant="text" :aria-label="tr('btnFiles')" @click="openFilesDialog(task)" />
                  <v-btn icon="mdi-tray-remove" size="x-small" variant="text" color="warning" :aria-label="tr('btnRemoveKeep')" @click="taskAction('delete', task.hash, false)" />
                  <v-btn icon="mdi-delete-forever" size="x-small" variant="text" color="error" :aria-label="tr('btnDeleteAll')" @click="openDeleteConfirm(task)" />
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <v-card-text v-else class="text-center py-10 text-medium-emphasis">{{ tr('emptyTasks') }}</v-card-text>
      </v-card>
    </div>

    <!-- Tab 3: Integrated Settings -->
    <div v-show="activeTab === 'settings'" class="drs-tab-panel">
      <v-card class="drs-section" rounded="lg" elevation="1">
        <v-card-title class="drs-settings-header">
          <div class="d-flex align-center ga-2">
            <v-icon icon="mdi-cog-outline" color="primary" aria-hidden="true" />
            <span class="text-subtitle-1 font-weight-bold text-wrap">{{ tr('settingsTitle') }}</span>
          </div>
          <div class="drs-settings-actions">
            <v-btn variant="tonal" size="small" prepend-icon="mdi-sync" :loading="syncingSources" class="drs-tap-btn" @click="syncSources">
              {{ isPhone ? tr('syncSourcesShort') : tr('syncSourcesBtn') }}
            </v-btn>
            <v-btn variant="tonal" size="small" prepend-icon="mdi-magic-staff" class="drs-tap-btn" @click="openWizard">
              {{ tr('setupWizard') }}
            </v-btn>
            <v-btn color="primary" size="small" variant="flat" prepend-icon="mdi-content-save" :loading="savingConfig" class="drs-tap-btn" @click="saveConfig">
              {{ tr('saveApplyBtn') }}
            </v-btn>
          </div>
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-card-pad">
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
            <v-col cols="12" md="4" class="pb-3">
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
            <v-col cols="12" sm="6" md="3" class="mt-2">
              <v-select v-model="cfgForm.default_sort" :items="sortOptions" item-title="title" item-value="value" :label="tr('sortLabel')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6" sm="6" md="3" class="mt-2">
              <v-text-field v-model.number="cfgForm.search_timeout" :label="tr('timeoutLabel')" type="number" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="6" sm="6" md="3" class="mt-2">
              <v-text-field v-model.number="cfgForm.search_budget" :label="tr('budgetLabel')" type="number" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" sm="6" md="3" class="mt-2">
              <v-text-field v-model.number="cfgForm.result_limit" :label="tr('limitLabel')" type="number" variant="outlined" density="comfortable" />
            </v-col>
          </v-row>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-settings-footer">
          <v-btn variant="tonal" color="info" prepend-icon="mdi-shield-check" class="drs-tap-btn" @click="openPreflight">
            {{ tr('envCheck') }}
          </v-btn>
          <v-spacer v-if="!isPhone" />
          <v-btn
            color="primary"
            variant="flat"
            min-height="44"
            :block="isPhone"
            prepend-icon="mdi-content-save"
            :loading="savingConfig"
            @click="saveConfig"
          >
            {{ tr('saveApplyBtn') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </div>

    <!-- Download Dialog -->
    <v-dialog v-model="downloadDialog" :fullscreen="isPhone" max-width="560" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3">
          <span class="text-subtitle-1 font-weight-bold text-wrap">{{ tr('dlDialogTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="downloadDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div class="text-body-2 font-weight-medium mb-3 drs-wrap-anywhere">{{ downloadTarget?.title }}</div>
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
            <v-col cols="12" sm="6">
              <v-text-field v-model="downloadForm.tag" :label="tr('tagLabel')" variant="outlined" density="comfortable" />
            </v-col>
            <v-col cols="12" sm="6">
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
          <div class="d-flex flex-wrap ga-4 mt-2">
            <v-switch v-model="downloadForm.paused" :label="tr('pausedStart')" density="compact" hide-details />
            <v-switch v-model="downloadForm.sequential" :label="tr('sequential')" density="compact" hide-details />
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer">
          <v-btn variant="text" min-height="44" @click="downloadDialog = false">{{ tr('cancel') }}</v-btn>
          <v-spacer />
          <v-btn color="primary" variant="flat" min-height="44" :loading="submittingDownload" @click="submitDownload">
            {{ tr('confirmDownload') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Delete-with-files Confirmation Dialog -->
    <v-dialog v-model="deleteConfirmDialog" max-width="460">
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="text-error text-subtitle-1 font-weight-bold">{{ tr('confirmDeleteTitle') }}</v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div class="mb-2">{{ tr('confirmDeleteBody') }}</div>
          <div class="text-body-2 font-weight-bold drs-wrap-anywhere">{{ deleteConfirmTask?.name }}</div>
        </v-card-text>
        <v-card-actions class="drs-dialog-footer">
          <v-btn variant="text" min-height="44" @click="deleteConfirmDialog = false">{{ tr('cancel') }}</v-btn>
          <v-spacer />
          <v-btn color="error" variant="flat" min-height="44" @click="confirmDeleteWithFiles">{{ tr('confirmDeleteBtn') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Files Dialog -->
    <v-dialog v-model="filesDialog" :fullscreen="isPhone" max-width="640" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3">
          <span class="text-subtitle-1 font-weight-bold">{{ tr('filesTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="filesDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div v-if="isPhone" class="drs-sublist">
            <div v-for="f in taskFiles" :key="f.index" class="drs-sublist-row">
              <div class="text-body-2 drs-wrap-anywhere">{{ f.name }}</div>
              <div class="d-flex justify-space-between text-caption text-medium-emphasis drs-mono mt-1">
                <span>{{ f.size_text }}</span>
                <span>{{ f.progress }}%</span>
              </div>
            </div>
          </div>
          <v-table v-else density="compact">
            <tbody>
              <tr v-for="f in taskFiles" :key="f.index">
                <td class="drs-wrap-anywhere">{{ f.name }}</td>
                <td class="text-right text-no-wrap drs-mono">{{ f.size_text }}</td>
                <td class="text-right text-no-wrap drs-mono">{{ f.progress }}%</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer">
          <v-spacer />
          <v-btn variant="tonal" min-height="44" @click="filesDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Preflight Dialog -->
    <v-dialog v-model="preflightDialog" :fullscreen="isPhone" max-width="640" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3">
          <span class="text-subtitle-1 font-weight-bold">{{ tr('preflightTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="preflightDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div v-if="preflightLoading" class="text-center py-6">{{ tr('preflightRunning') }}</div>
          <v-list v-else lines="two">
            <v-list-item v-for="c in preflightChecks" :key="c.id">
              <template #prepend>
                <v-icon
                  :icon="c.status === 'ok' ? 'mdi-check-circle' : c.status === 'warn' ? 'mdi-alert-circle' : 'mdi-close-circle'"
                  :color="c.status === 'ok' ? 'success' : c.status === 'warn' ? 'warning' : 'error'"
                />
              </template>
              <v-list-item-title class="font-weight-medium text-wrap">{{ c.title }}</v-list-item-title>
              <v-list-item-subtitle class="text-wrap">
                {{ c.detail }}
                <div v-if="c.hint" class="text-caption text-medium-emphasis mt-1">{{ c.hint }}</div>
              </v-list-item-subtitle>
            </v-list-item>
          </v-list>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer">
          <v-btn variant="tonal" min-height="44" :loading="preflightLoading" @click="runPreflight">{{ tr('preflightRerun') }}</v-btn>
          <v-spacer />
          <v-btn variant="text" min-height="44" @click="preflightDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Speed Test Dialog -->
    <v-dialog v-model="speedDialog" :fullscreen="isPhone" max-width="680" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3">
          <span class="text-subtitle-1 font-weight-bold">{{ tr('speedTestTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="speedDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div class="text-caption text-medium-emphasis mb-3">{{ tr('speedTestHint') }}</div>
          <div class="drs-speed-controls mb-3">
            <v-text-field v-model="probeKeyword" :label="tr('probeKeyword')" variant="outlined" density="compact" hide-details class="flex-grow-1" />
            <v-btn color="primary" min-height="40" :loading="speedLoading" @click="runSpeedTest">{{ tr('runSpeedTest') }}</v-btn>
          </div>
          <div v-if="speedResults.length > 0 && isPhone" class="drs-sublist">
            <div v-for="s in speedResults" :key="s.id" class="drs-sublist-row">
              <div class="d-flex align-center justify-space-between ga-2">
                <span class="text-body-2 font-weight-medium drs-wrap-anywhere">{{ s.name }}</span>
                <v-chip size="x-small" :color="s.ok ? 'success' : 'error'" variant="tonal">
                  {{ s.ok ? 'OK' : s.error || 'ERR' }}
                </v-chip>
              </div>
              <div class="text-caption text-medium-emphasis drs-mono mt-1">
                {{ tr('dedupSummary') }} {{ s.count }} · {{ s.ms }} ms
              </div>
            </div>
          </div>
          <v-table v-else-if="speedResults.length > 0" density="compact">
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
                <td class="text-right drs-mono">{{ s.count }}</td>
                <td class="text-right drs-mono">{{ s.ms }} ms</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer flex-wrap ga-2">
          <v-btn v-if="speedResults.some((x) => x.ok)" color="success" variant="tonal" min-height="40" @click="applyHealthyIndexers">
            {{ tr('applyHealthy') }}
          </v-btn>
          <v-btn v-if="speedResults.some((x) => x.ok)" color="primary" variant="tonal" min-height="40" @click="saveHealthyIndexers">
            {{ tr('saveHealthyBtn') }}
          </v-btn>
          <v-spacer />
          <v-btn variant="text" min-height="40" @click="speedDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- 3-Step Setup Wizard Dialog -->
    <v-dialog v-model="wizardDialog" :fullscreen="isPhone" max-width="640" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3">
          <div class="d-flex align-center ga-2">
            <v-icon icon="mdi-magic-staff" color="primary" aria-hidden="true" />
            <span class="text-subtitle-1 font-weight-bold">{{ tr('wizardTitle') }}</span>
          </div>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="wizardDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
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
                <v-btn size="small" variant="tonal" prepend-icon="mdi-flash" @click="cfgForm.jackett_host = 'http://jackett:9117'">
                  {{ tr('wizardFillJackett') }}
                </v-btn>
              </div>
              <v-text-field v-model="cfgForm.jackett_host" label="Jackett URL" placeholder="http://jackett:9117" variant="outlined" density="comfortable" class="mb-2" />
              <v-text-field v-model="cfgForm.jackett_api_key" label="Jackett API Key" type="password" :placeholder="tr('apiKeyPlaceholder')" variant="outlined" density="comfortable" />
            </template>
            <template v-else>
              <div class="mb-2">
                <v-btn size="small" variant="tonal" prepend-icon="mdi-flash" @click="cfgForm.prowlarr_host = 'http://prowlarr:9696'">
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
            <v-btn color="primary" variant="flat" min-height="44" prepend-icon="mdi-shield-check" :loading="savingConfig || preflightLoading" class="mb-3" @click="wizardSaveAndCheck">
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
                <v-list-item-title class="font-weight-medium text-wrap">{{ c.title }}</v-list-item-title>
                <v-list-item-subtitle class="text-wrap">
                  {{ c.detail }}
                  <div v-if="c.hint" class="text-caption text-medium-emphasis mt-1">{{ c.hint }}</div>
                </v-list-item-subtitle>
              </v-list-item>
            </v-list>
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer">
          <v-btn v-if="wizardStep > 1" variant="text" min-height="44" @click="wizardStep -= 1">{{ tr('wizardBack') }}</v-btn>
          <v-spacer />
          <v-btn v-if="wizardStep < 3" color="primary" variant="flat" min-height="44" @click="wizardStep += 1">{{ tr('wizardNext') }}</v-btn>
          <v-btn v-else color="success" variant="flat" min-height="44" @click="finishWizard">{{ tr('wizardDone') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-snackbar v-model="snackbar.show" :color="snackbar.color" timeout="3000" location="bottom">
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

const rootEl = ref(null)
const containerWidth = ref(typeof window !== 'undefined' ? window.innerWidth : 1024)
const isPhone = computed(() => containerWidth.value < 600)
const isNarrowPhone = computed(() => containerWidth.value < 380)
const isCompact = computed(() => containerWidth.value < 820)
let resizeObserver = null

function measureWidth() {
  if (rootEl.value && rootEl.value.clientWidth > 0) {
    containerWidth.value = rootEl.value.clientWidth
  } else if (typeof window !== 'undefined') {
    containerWidth.value = window.innerWidth
  }
}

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
const showStatsDetail = ref(false)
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
  showStatsDetail.value = false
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
  measureWidth()
  if (typeof ResizeObserver !== 'undefined' && rootEl.value) {
    resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        if (entry.contentRect.width > 0) {
          containerWidth.value = entry.contentRect.width
        }
      }
    })
    resizeObserver.observe(rootEl.value)
  }
  if (typeof window !== 'undefined') {
    window.addEventListener('resize', measureWidth)
  }
  await Promise.all([fetchPubKey(), loadStatus()])
  await Promise.all([loadDirs(), fetchTasks(), loadConfig()])
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
  if (resizeObserver) resizeObserver.disconnect()
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', measureWidth)
  }
})
</script>

<style scoped>
.drs-root {
  container: drs-root / inline-size;
  inline-size: 100%;
  max-inline-size: 100%;
  min-inline-size: 0;
  padding: 12px;
  box-sizing: border-box;
  overflow-wrap: break-word;
  padding-bottom: max(16px, env(safe-area-inset-bottom, 0px));
}

.drs-section,
.drs-tab-panel {
  max-inline-size: 100%;
  min-inline-size: 0;
}

.drs-mono {
  font-variant-numeric: tabular-nums;
}

.drs-wrap-anywhere {
  overflow-wrap: anywhere;
  word-break: break-word;
}

/* Header */
.drs-header {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 12px 16px;
}

.drs-header-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-inline-size: 0;
}

.drs-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  min-inline-size: 0;
  flex: 1 1 200px;
}

.drs-brand-text {
  min-inline-size: 0;
}

.drs-title {
  font-size: clamp(1.05rem, 0.95rem + 0.4vw, 1.25rem);
  line-height: 1.25;
}

.drs-subtitle {
  line-height: 1.35;
}

.drs-header-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.drs-status-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.drs-tap-btn {
  min-block-size: 36px;
}

@media (pointer: coarse) {
  .drs-tap-btn {
    min-block-size: 44px;
  }
}

.drs-lang-btn {
  min-inline-size: 48px;
}

.drs-tab-item {
  min-block-size: 44px;
  min-inline-size: 0;
  padding-inline: 10px;
}

.drs-is-phone .drs-tab-item {
  padding-inline: 6px;
  font-size: 0.85rem;
}

/* Cards & spacing (8pt rhythm) */
.drs-card-pad {
  padding: 16px;
}

.drs-card-pad-sm {
  padding: 12px 16px;
}

/* Search Bar (mobile-first: stacked full-width) */
.drs-search-bar {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  align-items: center;
}

.drs-search-input {
  inline-size: 100%;
  min-inline-size: 0;
}

.drs-search-input :deep(.v-field) {
  min-block-size: 48px;
}

.drs-search-params {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  min-inline-size: 0;
}

.drs-param-field {
  min-inline-size: 0;
}

.drs-search-btn {
  inline-size: 100%;
}

/* Filter Rows */
.drs-filter-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-inline-size: 0;
}

.drs-category-strip {
  max-inline-size: 100%;
  min-inline-size: 0;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.drs-chip-group {
  flex-wrap: nowrap;
}

.drs-chip-tap {
  flex-shrink: 0;
}

.drs-secondary-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-inline-size: 0;
}

.drs-local-filter {
  inline-size: 100%;
  min-inline-size: 0;
}

.drs-indexer-drawer {
  border-top: 1px solid rgba(128, 128, 128, 0.22);
}

/* Meta Summary Bar */
.drs-meta-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 10px 16px;
}

.drs-meta-text {
  min-inline-size: 0;
  line-height: 1.45;
}

/* Two-Row Card List (Compact / H5 Mode) */
.drs-card-list {
  display: flex;
  flex-direction: column;
}

.drs-item-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
  border-bottom: 1px solid rgba(128, 128, 128, 0.18);
  min-inline-size: 0;
}

.drs-item-card:last-child {
  border-bottom: none;
}

.drs-item-content {
  min-inline-size: 0;
}

.drs-item-title {
  font-size: 0.95rem;
  font-weight: 600;
  line-height: 1.42;
  overflow-wrap: break-word;
  word-break: break-word;
}

.drs-item-title-desktop {
  line-height: 1.4;
  overflow-wrap: break-word;
  word-break: break-word;
}

.drs-item-metrics {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-top: 8px;
}

.drs-metric-size {
  font-size: 0.85rem;
  font-weight: 600;
}

/* Row 2: Dedicated Action Row */
.drs-item-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px dashed rgba(128, 128, 128, 0.22);
}

.drs-primary-action {
  flex: 1 1 auto;
  min-block-size: 44px;
}

.drs-icon-action {
  flex: 0 0 44px;
  min-inline-size: 44px;
  min-block-size: 44px;
}

/* Downloads Toolbar & Two-Row Task Actions */
.drs-tasks-toolbar {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.drs-tasks-filters {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
  min-inline-size: 0;
}

.drs-task-select {
  min-inline-size: 0;
}

.drs-tasks-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.drs-tasks-btns {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.drs-task-actions {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 6px;
  padding-top: 10px;
  border-top: 1px dashed rgba(128, 128, 128, 0.22);
}

.drs-task-act-btn {
  min-inline-size: 0;
  inline-size: 100%;
  min-block-size: 44px;
}

/* Desktop Semantic Table */
.drs-table-wrap {
  overflow-x: auto;
  max-inline-size: 100%;
}

.drs-table {
  inline-size: 100%;
  border-collapse: separate;
  border-spacing: 0;
}

.drs-table thead {
  position: sticky;
  inset-block-start: 0;
  z-index: 1;
}

.drs-table th {
  text-align: left;
  font-size: 0.8125rem;
  font-weight: 600;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(128, 128, 128, 0.24);
  background: rgb(var(--v-theme-surface));
  white-space: nowrap;
}

.drs-table td {
  padding: 12px 16px;
  border-bottom: 1px solid rgba(128, 128, 128, 0.14);
  vertical-align: middle;
}

.drs-table tbody tr:hover td {
  background: rgba(128, 128, 128, 0.06);
}

/* Settings Header & Footer */
.drs-settings-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
}

.drs-settings-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.drs-settings-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
}

/* Dialogs & Sublists */
.drs-dialog-card {
  display: flex;
  flex-direction: column;
  max-block-size: 100dvh;
}

.drs-dialog-body {
  overflow-y: auto;
  max-block-size: min(76dvh, 680px);
}

.drs-dialog-footer {
  padding: 12px 16px;
  padding-bottom: max(12px, env(safe-area-inset-bottom, 0px));
}

.drs-speed-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.drs-sublist {
  display: flex;
  flex-direction: column;
}

.drs-sublist-row {
  padding: 10px 0;
  border-bottom: 1px solid rgba(128, 128, 128, 0.18);
}

.drs-sublist-row:last-child {
  border-bottom: none;
}

/* Container Query Breakpoints (Tablet & Desktop) */
@container drs-root (inline-size >= 600px) {
  .drs-root {
    padding: 16px;
  }

  .drs-chip-group {
    flex-wrap: wrap;
  }

  .drs-local-filter {
    inline-size: 240px;
    max-inline-size: 280px;
    flex: 0 0 240px;
  }

  .drs-tasks-filters {
    grid-template-columns: repeat(2, minmax(180px, 240px));
  }
}

@container drs-root (inline-size >= 820px) {
  .drs-local-filter {
    max-inline-size: 300px;
    flex: 0 0 280px;
  }

  .drs-search-bar {
    grid-template-columns: minmax(280px, 1fr) minmax(240px, 280px) auto;
  }

  .drs-search-params {
    grid-template-columns: 1.35fr 0.9fr;
  }

  .drs-search-btn {
    inline-size: auto;
    min-inline-size: 132px;
  }

  .drs-tasks-toolbar {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }

  .drs-tasks-controls {
    justify-content: flex-end;
  }
}
</style>
