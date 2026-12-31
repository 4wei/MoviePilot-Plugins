<template>
  <div
    ref="rootEl"
    class="drs-root"
    :class="{ 'drs-is-phone': isPhone, 'drs-is-compact': isCompact }"
    :lang="locale === 'zh' ? 'zh-Hans' : 'en'"
  >
    <!-- Unified Compact Shell Header -->
    <header class="drs-panel drs-shell-header">
      <div class="drs-header-main">
        <div class="drs-brand">
          <v-icon icon="mdi-magnify" size="18" class="drs-brand-mark" aria-hidden="true" />
          <div class="drs-brand-copy">
            <div class="drs-title-row">
              <h1 class="drs-title">{{ tr('appTitle') }}</h1>
              <div v-if="!isPhone" class="drs-status-inline drs-mono" :title="e2eeActive ? `X25519 + ChaCha20-Poly1305 · ${e2eeKeyId}` : ''">
                <span class="drs-status-item">
                  <span class="drs-dot" :class="e2eeActive ? 'drs-dot--ok' : 'drs-dot--warn'" />
                  <span>{{ e2eeActive ? tr('statusE2eeShort') : tr('statusHttpShort') }}</span>
                </span>
                <span class="drs-sep">·</span>
                <span class="drs-status-item">
                  <span class="drs-dot" :class="status.indexer_configured ? 'drs-dot--ok' : 'drs-dot--err'" />
                  <span>{{ status.indexers.length }} {{ tr('indexersUnit') }}</span>
                </span>
                <span class="drs-sep">·</span>
                <span class="drs-status-item">
                  <span class="drs-dot" :class="status.downloader_ok ? 'drs-dot--ok' : 'drs-dot--err'" />
                  <span>{{ status.active_downloader || 'DL' }}</span>
                </span>
              </div>
            </div>
          </div>
        </div>

        <div class="drs-header-actions">
          <button
            type="button"
            class="drs-ghost-btn"
            :aria-label="tr('envCheck')"
            @click="openPreflight"
          >
            <v-icon icon="mdi-shield-check-outline" size="16" aria-hidden="true" />
            <span v-if="!isNarrowPhone">{{ isPhone ? tr('envCheckShort') : tr('envCheck') }}</span>
          </button>
          <button
            type="button"
            class="drs-ghost-btn"
            :aria-label="tr('speedTest')"
            @click="openSpeedTest"
          >
            <v-icon icon="mdi-speedometer" size="16" aria-hidden="true" />
            <span v-if="!isNarrowPhone">{{ isPhone ? tr('speedTestShort') : tr('speedTest') }}</span>
          </button>
          <button
            type="button"
            class="drs-ghost-btn drs-lang-btn drs-mono"
            :aria-label="locale === 'zh' ? 'Switch to English' : '切换中文'"
            @click="toggleLocale"
          >
            {{ locale === 'zh' ? 'EN' : '中文' }}
          </button>
        </div>
      </div>

      <div v-if="isPhone" class="drs-status-mobile drs-mono">
        <span class="drs-status-item">
          <span class="drs-dot" :class="e2eeActive ? 'drs-dot--ok' : 'drs-dot--warn'" />
          <span>{{ e2eeActive ? tr('statusE2eeShort') : tr('statusHttpShort') }}</span>
        </span>
        <span class="drs-sep">·</span>
        <span class="drs-status-item">
          <span class="drs-dot" :class="status.indexer_configured ? 'drs-dot--ok' : 'drs-dot--err'" />
          <span>{{ status.indexers.length }} {{ tr('indexersUnit') }}</span>
        </span>
        <span class="drs-sep">·</span>
        <span class="drs-status-item">
          <span class="drs-dot" :class="status.downloader_ok ? 'drs-dot--ok' : 'drs-dot--err'" />
          <span>{{ status.active_downloader || 'DL' }}</span>
        </span>
      </div>

      <nav class="drs-nav-tabs" role="tablist" :aria-label="tr('appTitle')">
        <button
          type="button"
          role="tab"
          :aria-selected="activeTab === 'search'"
          class="drs-nav-tab"
          :class="{ 'is-active': activeTab === 'search' }"
          @click="activeTab = 'search'"
        >
          <v-icon v-if="!isNarrowPhone" icon="mdi-magnify" size="16" aria-hidden="true" />
          <span>{{ tr('tabSearch') }}</span>
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="activeTab === 'tasks'"
          class="drs-nav-tab"
          :class="{ 'is-active': activeTab === 'tasks' }"
          @click="activeTab = 'tasks'"
        >
          <v-icon v-if="!isNarrowPhone" icon="mdi-download-outline" size="16" aria-hidden="true" />
          <span>{{ tr('tabTasks') }}</span>
          <span v-if="tasks.length > 0" class="drs-tab-count drs-mono">{{ tasks.length }}</span>
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="activeTab === 'settings'"
          class="drs-nav-tab"
          :class="{ 'is-active': activeTab === 'settings' }"
          @click="activeTab = 'settings'"
        >
          <v-icon v-if="!isNarrowPhone" icon="mdi-cog-outline" size="16" aria-hidden="true" />
          <span>{{ tr('tabSettings') }}</span>
        </button>
      </nav>
    </header>

    <!-- Tab 1: Search -->
    <section v-show="activeTab === 'search'" class="drs-tab-panel">
      <!-- Compact Search & Filter Bar -->
      <div class="drs-panel drs-search-panel">
        <div class="drs-search-row">
          <div class="drs-search-box">
            <v-icon icon="mdi-magnify" size="18" class="drs-search-ico" aria-hidden="true" />
            <input
              v-model="keyword"
              type="search"
              inputmode="search"
              enterkeyhint="search"
              class="drs-search-native"
              :placeholder="isPhone ? tr('searchPlaceholder') : tr('searchPlaceholderLong')"
              :aria-label="tr('searchAriaLabel')"
              @keyup.enter="doSearch"
            />
            <button
              v-if="keyword"
              type="button"
              class="drs-clear-btn"
              aria-label="Clear"
              @click="keyword = ''"
            >
              <v-icon icon="mdi-close" size="16" aria-hidden="true" />
            </button>
          </div>
          <button
            type="button"
            class="drs-primary-btn drs-search-submit"
            :disabled="searching"
            @click="doSearch"
          >
            <v-progress-circular v-if="searching" indeterminate size="16" width="2" />
            <span v-else>{{ isPhone ? tr('searchBtnShort') : tr('searchBtn') }}</span>
          </button>
        </div>

        <!-- Category Strip -->
        <div class="drs-cat-bar" role="group" :aria-label="tr('categoryLabel')">
          <button
            v-for="c in categories"
            :key="c.value"
            type="button"
            class="drs-cat-btn"
            :class="{ 'is-active': category === c.value }"
            @click="category = c.value"
          >
            {{ c.title }}
          </button>
        </div>

        <!-- Single-Line Filter Summary Bar -->
        <div class="drs-filter-bar">
          <button
            type="button"
            class="drs-filter-toggle"
            :class="{ 'is-open': showFilters }"
            :aria-expanded="showFilters"
            @click="showFilters = !showFilters"
          >
            <v-icon icon="mdi-tune-variant" size="15" aria-hidden="true" />
            <span class="drs-filter-label">{{ tr('filtersToggle') }}</span>
            <span class="drs-filter-summary drs-mono">{{ filterSummaryText }}</span>
            <span v-if="hasCustomFilters" class="drs-dot drs-dot--accent" aria-hidden="true" />
            <v-icon :icon="showFilters ? 'mdi-chevron-up' : 'mdi-chevron-down'" size="16" class="drs-chev" aria-hidden="true" />
          </button>

          <div v-if="results.length > 0 && !isPhone" class="drs-local-box">
            <v-icon icon="mdi-filter-outline" size="15" class="drs-search-ico" aria-hidden="true" />
            <input
              v-model="localFilter"
              type="search"
              class="drs-local-native"
              :placeholder="tr('localFilterPlaceholder')"
              :aria-label="tr('localFilterPlaceholder')"
            />
            <button v-if="localFilter" type="button" class="drs-clear-btn" aria-label="Clear filter" @click="localFilter = ''">
              <v-icon icon="mdi-close" size="14" aria-hidden="true" />
            </button>
          </div>
        </div>

        <!-- Host-CSS-Immune Filter Drawer -->
        <div v-show="showFilters" class="drs-filter-drawer">
            <div class="drs-filter-grid">
              <div class="drs-field">
                <label class="drs-field-label" for="drs-sort-select">{{ tr('sortLabel') }}</label>
                <div class="drs-select-wrap">
                  <select id="drs-sort-select" v-model="sortBy" class="drs-control drs-select">
                    <option v-for="opt in sortOptions" :key="opt.value" :value="opt.value">{{ opt.title }}</option>
                  </select>
                  <v-icon icon="mdi-chevron-down" size="16" class="drs-select-chev" aria-hidden="true" />
                </div>
              </div>

              <div class="drs-field">
                <label class="drs-field-label" for="drs-min-seeders">{{ tr('minSeedersShort') }}</label>
                <input
                  id="drs-min-seeders"
                  v-model.number="minSeeders"
                  type="number"
                  inputmode="numeric"
                  min="0"
                  class="drs-control drs-mono"
                />
              </div>

              <div class="drs-field drs-field-toggle">
                <span class="drs-field-label">{{ tr('preferChinese') }}</span>
                <button
                  type="button"
                  role="switch"
                  :aria-checked="preferChinese"
                  class="drs-switch-pill"
                  :class="{ 'is-on': preferChinese }"
                  @click="preferChinese = !preferChinese"
                >
                  <span class="drs-switch-track"><span class="drs-switch-thumb" /></span>
                  <span>{{ preferChinese ? (locale === 'zh' ? '已开启' : 'On') : (locale === 'zh' ? '已关闭' : 'Off') }}</span>
                </button>
              </div>
            </div>

            <div class="drs-indexer-section">
              <div class="drs-indexer-head">
                <span class="drs-field-label">
                  {{ tr('selectedIndexers') }} <span class="drs-mono">{{ selectedIndexers.length }} / {{ status.indexers.length }}</span> {{ tr('indexersUnit') }}
                </span>
                <div class="d-flex align-center ga-2">
                  <button type="button" class="drs-text-link" @click="selectAllIndexers">{{ tr('selectAll') }}</button>
                  <span class="drs-sep">·</span>
                  <button type="button" class="drs-text-link" @click="selectedIndexers = []">{{ tr('selectNone') }}</button>
                </div>
              </div>
              <div v-if="status.indexers.length > 0" class="drs-idx-grid">
                <button
                  v-for="idx in status.indexers"
                  :key="idx.id"
                  type="button"
                  class="drs-idx-tag"
                  :class="{ 'is-selected': selectedIndexers.includes(idx.id) }"
                  @click="toggleIndexer(idx.id)"
                >
                  {{ idx.name }}
                </button>
              </div>
            </div>
        </div>
      </div>

      <!-- Mobile Local Filter (only when results exist) -->
      <div v-if="results.length > 0 && isPhone" class="drs-local-box drs-local-box--mobile">
        <v-icon icon="mdi-filter-outline" size="15" class="drs-search-ico" aria-hidden="true" />
        <input
          v-model="localFilter"
          type="search"
          class="drs-local-native"
          :placeholder="tr('localFilterPlaceholder')"
          :aria-label="tr('localFilterPlaceholder')"
        />
        <button v-if="localFilter" type="button" class="drs-clear-btn" aria-label="Clear filter" @click="localFilter = ''">
          <v-icon icon="mdi-close" size="14" aria-hidden="true" />
        </button>
      </div>

      <!-- Search Meta & Type Filter Strip -->
      <div v-if="searchMeta || results.length > 0" class="drs-results-toolbar">
        <div v-if="searchMeta" class="drs-meta-row">
          <div class="drs-meta-line drs-mono">
            <strong class="drs-meta-kw">{{ searchMeta.keyword }}</strong>
            <span class="drs-sep">·</span>
            <span>{{ tr('hitSummary') }} {{ searchMeta.raw_count }}</span>
            <span class="drs-sep">·</span>
            <span>{{ tr('dedupSummary') }} {{ filteredResults.length }}</span>
            <span class="drs-sep">·</span>
            <span>{{ (searchMeta.elapsed_ms / 1000).toFixed(1) }}s</span>
          </div>
          <button
            type="button"
            class="drs-text-link drs-mono"
            @click="showStatsDetail = !showStatsDetail"
          >
            {{ tr('expandStats') }} ({{ searchMeta.stats.length }})
            <v-icon :icon="showStatsDetail ? 'mdi-chevron-up' : 'mdi-chevron-down'" size="14" aria-hidden="true" />
          </button>
        </div>

        <v-expand-transition>
          <div v-show="showStatsDetail && searchMeta" class="drs-stats-detail drs-mono">
            <span
              v-for="st in (searchMeta?.stats || [])"
              :key="st.id"
              class="drs-stat-chip"
              :class="!st.ok ? 'is-err' : st.count > 0 ? 'is-ok' : ''"
            >
              <span class="drs-dot" :class="!st.ok ? 'drs-dot--err' : st.count > 0 ? 'drs-dot--ok' : 'drs-dot--muted'" />
              {{ st.name }} {{ st.ok ? st.count : 'ERR' }} · {{ (st.ms / 1000).toFixed(1) }}s
            </span>
          </div>
        </v-expand-transition>

        <div v-if="results.length > 0" class="drs-type-bar">
          <div class="drs-type-scroll">
            <button
              v-for="ft in availableFileTypes"
              :key="ft.code"
              type="button"
              class="drs-type-btn"
              :class="{ 'is-active': fileTypeFilter === ft.code }"
              @click="fileTypeFilter = ft.code"
            >
              <span>{{ ft.label }}</span>
              <span class="drs-type-cnt drs-mono">{{ ft.count }}</span>
            </button>
          </div>
          <button
            type="button"
            class="drs-cn-toggle"
            :class="{ 'is-active': onlyChinese }"
            @click="onlyChinese = !onlyChinese"
          >
            <span class="drs-dot" :class="onlyChinese ? 'drs-dot--ok' : 'drs-dot--muted'" />
            <span>{{ tr('onlyChinese') }}</span>
            <span class="drs-mono">{{ chineseCount }}</span>
          </button>
        </div>
      </div>

      <!-- Results Panel -->
      <div class="drs-panel drs-results-panel">
        <v-progress-linear v-if="searching" indeterminate color="primary" height="2" />

        <!-- H5 / Compact Mode: Two-Row Instrument Cards -->
        <div
          v-if="filteredResults.length > 0 && isCompact"
          class="drs-list"
          role="region"
          :aria-label="tr('resultsRegionLabel')"
        >
          <article
            v-for="(item, i) in filteredResults"
            :key="item.infohash || (item.indexer_id + '-' + i)"
            class="drs-row-card"
          >
            <!-- Row 1: Title + Quiet Mono Metadata -->
            <div class="drs-row-body">
              <div class="drs-item-title">{{ item.title }}</div>
              <div class="drs-meta-ruler drs-mono">
                <span class="drs-size-val">{{ item.size_text }}</span>
                <span class="drs-sep">·</span>
                <span class="drs-seed-val" :class="seederClass(item.seeders)">
                  {{ item.seeders }} / {{ item.leechers }}
                </span>
                <template v-if="item.pubdate">
                  <span class="drs-sep">·</span>
                  <span class="drs-muted">{{ item.pubdate }}</span>
                </template>
                <template v-if="item.sites && item.sites.length > 0">
                  <span class="drs-sep">·</span>
                  <span class="drs-muted">{{ item.sites.slice(0, 2).join(', ') }}</span>
                </template>
                <span class="drs-sep">·</span>
                <span class="drs-muted">{{ item.is_magnet ? tr('badgeMagnet') : tr('badgeTorrent') }}</span>
              </div>
              <div v-if="item.is_chinese || (item.file_type && item.file_type !== 'other')" class="drs-quiet-tags">
                <span v-if="item.is_chinese" class="drs-tag drs-tag--ok">{{ tr('badgeChinese') }}</span>
                <span v-if="item.file_type && item.file_type !== 'other'" class="drs-tag">{{ fileTypeLabel(item.file_type) }}</span>
              </div>
            </div>

            <!-- Row 2: Full-Width Thumb-Zone Actions -->
            <div class="drs-row-actions">
              <button
                type="button"
                class="drs-primary-btn drs-row-primary"
                @click="openDownloadDialog(item)"
              >
                <v-icon icon="mdi-download" size="16" aria-hidden="true" />
                <span>{{ tr('btnDownload') }}</span>
              </button>
              <button
                v-if="item.magnet || item.download_url"
                type="button"
                class="drs-icon-btn"
                :aria-label="tr('btnCopy')"
                @click="copyText(item.magnet || item.download_url)"
              >
                <v-icon icon="mdi-content-copy" size="16" aria-hidden="true" />
              </button>
              <a
                v-if="safeHttpUrl(item.details_url)"
                class="drs-icon-btn"
                :aria-label="tr('btnOpen')"
                :href="safeHttpUrl(item.details_url)"
                target="_blank"
                rel="noopener noreferrer"
              >
                <v-icon icon="mdi-open-in-new" size="16" aria-hidden="true" />
              </a>
            </div>
          </article>
        </div>

        <!-- Desktop Mode: Precision Semantic Table -->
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
                <th class="text-right" style="width: 108px;">{{ tr('colSize') }}</th>
                <th class="text-right" style="width: 108px;">{{ tr('colPeers') }}</th>
                <th style="width: 120px;">{{ tr('colDate') }}</th>
                <th class="text-right" style="width: 168px;">{{ tr('colActions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(item, i) in filteredResults" :key="item.infohash || (item.indexer_id + '-' + i)">
                <td>
                  <div class="drs-item-title-desktop">{{ item.title }}</div>
                  <div class="drs-meta-ruler-sm drs-mono">
                    <span v-if="item.is_chinese" class="drs-tag drs-tag--ok">{{ tr('badgeChinese') }}</span>
                    <span v-if="item.file_type && item.file_type !== 'other'" class="drs-tag">{{ fileTypeLabel(item.file_type) }}</span>
                    <span v-for="site in item.sites" :key="site" class="drs-tag">{{ site }}</span>
                    <span class="drs-muted">{{ item.is_magnet ? tr('badgeMagnet') : tr('badgeTorrent') }}</span>
                  </div>
                </td>
                <td class="text-right text-no-wrap drs-mono drs-size-val">{{ item.size_text }}</td>
                <td class="text-right text-no-wrap drs-mono">
                  <span class="drs-seed-val" :class="seederClass(item.seeders)">
                    {{ item.seeders }} / {{ item.leechers }}
                  </span>
                </td>
                <td class="text-no-wrap drs-mono drs-muted">{{ item.pubdate || '—' }}</td>
                <td class="text-right text-no-wrap">
                  <div class="drs-table-actions">
                    <button type="button" class="drs-primary-btn drs-btn-sm" @click="openDownloadDialog(item)">
                      <v-icon icon="mdi-download" size="14" aria-hidden="true" />
                      <span>{{ tr('btnDownload') }}</span>
                    </button>
                    <button
                      v-if="item.magnet || item.download_url"
                      type="button"
                      class="drs-icon-btn drs-icon-btn--sm"
                      :aria-label="tr('btnCopy')"
                      @click="copyText(item.magnet || item.download_url)"
                    >
                      <v-icon icon="mdi-content-copy" size="15" aria-hidden="true" />
                    </button>
                    <a
                      v-if="safeHttpUrl(item.details_url)"
                      class="drs-icon-btn drs-icon-btn--sm"
                      :aria-label="tr('btnOpen')"
                      :href="safeHttpUrl(item.details_url)"
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      <v-icon icon="mdi-open-in-new" size="15" aria-hidden="true" />
                    </a>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Empty State -->
        <div v-else class="drs-empty">
          <v-icon :icon="searching ? 'mdi-loading' : 'mdi-magnify'" size="28" class="drs-empty-ico" aria-hidden="true" />
          <template v-if="!status.indexer_configured && !searching">
            <div class="drs-empty-text">{{ tr('notConfiguredHint') }}</div>
            <div class="drs-empty-actions">
              <button type="button" class="drs-primary-btn" @click="openWizard">
                {{ tr('setupWizard') }}
              </button>
              <button type="button" class="drs-ghost-btn" @click="activeTab = 'settings'">
                {{ tr('goSettings') }}
              </button>
            </div>
          </template>
          <div v-else-if="searching" class="drs-empty-text">{{ tr('searching') }}</div>
          <template v-else>
            <div class="drs-empty-text">{{ tr('emptySearch') }}</div>
            <div class="drs-sample-row">
              <span class="drs-muted">{{ tr('trySample') }}</span>
              <button
                v-for="sample in ['Ubuntu', 'LibreOffice', 'Python']"
                :key="sample"
                type="button"
                class="drs-sample-btn drs-mono"
                @click="runSampleSearch(sample)"
              >
                {{ sample }}
              </button>
            </div>
          </template>
        </div>
      </div>
    </section>

    <!-- Tab 2: Downloader Management -->
    <section v-show="activeTab === 'tasks'" class="drs-tab-panel">
      <div class="drs-panel drs-tasks-panel">
        <div class="drs-tasks-toolbar">
          <div class="drs-tasks-selects">
            <div v-if="status.downloaders && status.downloaders.length > 0" class="drs-field">
              <label class="drs-field-label" for="drs-dl-select">{{ tr('dlInstance') }}</label>
              <div class="drs-select-wrap">
                <select id="drs-dl-select" v-model="selectedDownloader" class="drs-control drs-select" @change="fetchTasks">
                  <option v-for="dl in status.downloaders" :key="dl.name" :value="dl.name">{{ dl.name }}</option>
                </select>
                <v-icon icon="mdi-chevron-down" size="16" class="drs-select-chev" aria-hidden="true" />
              </div>
            </div>
            <div class="drs-field">
              <label class="drs-field-label" for="drs-tag-select">{{ tr('tasksTagFilter') }}</label>
              <div class="drs-select-wrap">
                <select id="drs-tag-select" v-model="taskTagFilter" class="drs-control drs-select" @change="fetchTasks">
                  <option v-for="opt in taskTagOptions" :key="opt.value" :value="opt.value">{{ opt.title }}</option>
                </select>
                <v-icon icon="mdi-chevron-down" size="16" class="drs-select-chev" aria-hidden="true" />
              </div>
            </div>
          </div>

          <div class="drs-tasks-meta-bar">
            <div class="drs-speed-readout drs-mono">
              <span>↓ {{ transfer.dl_speed_text }}</span>
              <span class="drs-sep">·</span>
              <span>↑ {{ transfer.up_speed_text }}</span>
            </div>
            <div class="drs-tasks-btns">
              <button
                type="button"
                role="switch"
                :aria-checked="autoRefreshTasks"
                class="drs-ghost-btn drs-btn-sm"
                :class="{ 'is-active': autoRefreshTasks }"
                @click="autoRefreshTasks = !autoRefreshTasks"
              >
                <span class="drs-dot" :class="autoRefreshTasks ? 'drs-dot--ok' : 'drs-dot--muted'" />
                <span>{{ isPhone ? '5s' : tr('autoRefresh') }}</span>
              </button>
              <button
                type="button"
                class="drs-ghost-btn drs-btn-sm"
                :disabled="cleaning"
                @click="cleanupCompleted"
              >
                <v-icon icon="mdi-broom" size="15" aria-hidden="true" />
                <span>{{ isPhone ? (locale === 'zh' ? '清理' : 'Clean') : tr('cleanupNow') }}</span>
              </button>
              <button
                type="button"
                class="drs-ghost-btn drs-btn-sm"
                :disabled="loadingTasks"
                :aria-label="tr('refresh')"
                @click="fetchTasks"
              >
                <v-icon icon="mdi-refresh" size="15" aria-hidden="true" />
                <span v-if="!isPhone">{{ tr('refresh') }}</span>
              </button>
            </div>
          </div>
        </div>

        <div class="drs-divider" />

        <!-- H5 / Compact Mode: State-Aware Two-Row Task Cards -->
        <div
          v-if="tasks.length > 0 && isCompact"
          class="drs-list"
          role="region"
          :aria-label="tr('tasksRegionLabel')"
        >
          <article v-for="task in tasks" :key="task.hash" class="drs-row-card">
            <div class="drs-row-body">
              <div class="drs-task-head">
                <div class="drs-item-title flex-grow-1">{{ task.name }}</div>
                <span class="drs-state-pill drs-mono">
                  <span class="drs-dot" :class="taskStateDotClass(task.state)" />
                  <span>{{ task.state }}</span>
                </span>
              </div>

              <div class="drs-progress-row">
                <div class="drs-progress-track">
                  <div class="drs-progress-fill" :style="{ width: `${Math.min(100, Math.max(0, Number(task.progress || 0)))}%` }" />
                </div>
                <span class="drs-progress-pct drs-mono">{{ task.progress }}%</span>
              </div>

              <div class="drs-meta-ruler drs-mono">
                <span class="drs-size-val">{{ task.size_text }}</span>
                <span class="drs-sep">·</span>
                <span>↓ {{ task.dlspeed_text }}</span>
                <span class="drs-sep">·</span>
                <span class="drs-muted">↑ {{ task.upspeed_text }}</span>
              </div>
              <div class="drs-task-path drs-mono">
                <span>{{ task.save_path }}</span>
                <span v-if="task.tags"> · [{{ task.tags }}]</span>
              </div>
            </div>

            <!-- Row 2: Anti-Mis-Tap State-Aware Actions -->
            <div class="drs-task-action-row">
              <button
                type="button"
                class="drs-ghost-btn drs-task-main-btn"
                @click="taskAction(isTaskPaused(task.state) ? 'resume' : 'pause', task.hash)"
              >
                <v-icon :icon="isTaskPaused(task.state) ? 'mdi-play' : 'mdi-pause'" size="16" aria-hidden="true" />
                <span>{{ isTaskPaused(task.state) ? tr('btnResume') : tr('btnPause') }}</span>
              </button>
              <button
                type="button"
                class="drs-ghost-btn drs-task-sub-btn"
                @click="openFilesDialog(task)"
              >
                <v-icon icon="mdi-file-tree-outline" size="16" aria-hidden="true" />
                <span>{{ tr('btnFiles') }}</span>
              </button>
              <button
                type="button"
                class="drs-ghost-btn drs-task-sub-btn drs-btn-warn"
                :aria-label="tr('btnRemoveKeep')"
                @click="taskAction('delete', task.hash, false)"
              >
                <v-icon icon="mdi-tray-remove" size="16" aria-hidden="true" />
                <span>{{ locale === 'zh' ? '移种' : 'Keep' }}</span>
              </button>
              <v-menu location="bottom end">
                <template #activator="{ props: menuProps }">
                  <button
                    v-bind="menuProps"
                    type="button"
                    class="drs-icon-btn"
                    :aria-label="tr('moreActions')"
                  >
                    <v-icon icon="mdi-dots-horizontal" size="18" aria-hidden="true" />
                  </button>
                </template>
                <v-list density="compact" min-width="180">
                  <v-list-item prepend-icon="mdi-bullhorn-outline" :title="tr('btnReannounce')" @click="taskAction('reannounce', task.hash)" />
                  <v-list-item prepend-icon="mdi-tray-remove" :title="tr('btnRemoveKeep')" @click="taskAction('delete', task.hash, false)" />
                  <v-divider class="my-1" />
                  <v-list-item prepend-icon="mdi-delete-outline" class="text-error" :title="tr('btnDeleteAll')" @click="openDeleteConfirm(task)" />
                </v-list>
              </v-menu>
            </div>
          </article>
        </div>

        <!-- Desktop Mode: Precision Task Table -->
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
                <th style="width: 168px;">{{ tr('colProgress') }}</th>
                <th class="text-right" style="width: 156px;">{{ tr('colSpeed') }}</th>
                <th style="width: 120px;">{{ tr('colState') }}</th>
                <th class="text-right" style="width: 210px;">{{ tr('colActions') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="task in tasks" :key="task.hash">
                <td>
                  <div class="drs-item-title-desktop">{{ task.name }}</div>
                  <div class="drs-task-path drs-mono">
                    {{ task.size_text }} · {{ task.save_path }}
                    <span v-if="task.tags"> · [{{ task.tags }}]</span>
                  </div>
                </td>
                <td>
                  <div class="drs-progress-row">
                    <div class="drs-progress-track">
                      <div class="drs-progress-fill" :style="{ width: `${Math.min(100, Math.max(0, Number(task.progress || 0)))}%` }" />
                    </div>
                    <span class="drs-progress-pct drs-mono">{{ task.progress }}%</span>
                  </div>
                </td>
                <td class="text-right text-no-wrap drs-mono">
                  <div class="drs-size-val">↓ {{ task.dlspeed_text }}</div>
                  <div class="drs-muted drs-text-xs">↑ {{ task.upspeed_text }}</div>
                </td>
                <td>
                  <span class="drs-state-pill drs-mono">
                    <span class="drs-dot" :class="taskStateDotClass(task.state)" />
                    <span>{{ task.state }}</span>
                  </span>
                </td>
                <td class="text-right text-no-wrap">
                  <div class="drs-table-actions">
                    <button
                      type="button"
                      class="drs-icon-btn drs-icon-btn--sm"
                      :aria-label="isTaskPaused(task.state) ? tr('btnResume') : tr('btnPause')"
                      :title="isTaskPaused(task.state) ? tr('btnResume') : tr('btnPause')"
                      @click="taskAction(isTaskPaused(task.state) ? 'resume' : 'pause', task.hash)"
                    >
                      <v-icon :icon="isTaskPaused(task.state) ? 'mdi-play' : 'mdi-pause'" size="15" aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      class="drs-icon-btn drs-icon-btn--sm"
                      :aria-label="tr('btnFiles')"
                      :title="tr('btnFiles')"
                      @click="openFilesDialog(task)"
                    >
                      <v-icon icon="mdi-file-tree-outline" size="15" aria-hidden="true" />
                    </button>
                    <button
                      type="button"
                      class="drs-icon-btn drs-icon-btn--sm drs-btn-warn"
                      :aria-label="tr('btnRemoveKeep')"
                      :title="tr('btnRemoveKeep')"
                      @click="taskAction('delete', task.hash, false)"
                    >
                      <v-icon icon="mdi-tray-remove" size="15" aria-hidden="true" />
                    </button>
                    <v-menu location="bottom end">
                      <template #activator="{ props: menuProps }">
                        <button
                          v-bind="menuProps"
                          type="button"
                          class="drs-icon-btn drs-icon-btn--sm"
                          :aria-label="tr('moreActions')"
                        >
                          <v-icon icon="mdi-dots-horizontal" size="16" aria-hidden="true" />
                        </button>
                      </template>
                      <v-list density="compact" min-width="180">
                        <v-list-item prepend-icon="mdi-bullhorn-outline" :title="tr('btnReannounce')" @click="taskAction('reannounce', task.hash)" />
                        <v-list-item prepend-icon="mdi-tray-remove" :title="tr('btnRemoveKeep')" @click="taskAction('delete', task.hash, false)" />
                        <v-divider class="my-1" />
                        <v-list-item prepend-icon="mdi-delete-outline" class="text-error" :title="tr('btnDeleteAll')" @click="openDeleteConfirm(task)" />
                      </v-list>
                    </v-menu>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-else class="drs-empty">
          <v-icon icon="mdi-download-off-outline" size="28" class="drs-empty-ico" aria-hidden="true" />
          <div class="drs-empty-text">{{ tr('emptyTasks') }}</div>
        </div>
      </div>
    </section>

    <!-- Tab 3: Integrated Settings -->
    <section v-show="activeTab === 'settings'" class="drs-tab-panel">
      <div class="drs-panel">
        <div class="drs-settings-header">
          <div class="d-flex align-center ga-2 min-w-0">
            <v-icon icon="mdi-cog-outline" size="18" class="drs-muted" aria-hidden="true" />
            <span class="drs-section-title">{{ tr('settingsTitle') }}</span>
          </div>
          <div class="drs-settings-actions">
            <button type="button" class="drs-ghost-btn drs-btn-sm" :disabled="syncingSources" @click="syncSources">
              <v-icon icon="mdi-sync" size="15" aria-hidden="true" />
              <span>{{ isPhone ? tr('syncSourcesShort') : tr('syncSourcesBtn') }}</span>
            </button>
            <button type="button" class="drs-ghost-btn drs-btn-sm" @click="openWizard">
              <v-icon icon="mdi-magic-staff" size="15" aria-hidden="true" />
              <span>{{ tr('setupWizard') }}</span>
            </button>
            <button type="button" class="drs-primary-btn drs-btn-sm" :disabled="savingConfig" @click="saveConfig">
              <v-icon icon="mdi-content-save-outline" size="15" aria-hidden="true" />
              <span>{{ tr('saveApplyBtn') }}</span>
            </button>
          </div>
        </div>

        <div class="drs-divider" />

        <div class="drs-settings-body">
          <div class="drs-notice mb-4">
            <v-icon icon="mdi-information-outline" size="16" class="drs-muted flex-shrink-0 mt-0.5" aria-hidden="true" />
            <span>{{ tr('configNotice') }}</span>
          </div>

          <div class="drs-group-heading">{{ tr('sectionIndexer') }}</div>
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

          <div class="drs-divider my-4" />
          <div class="drs-group-heading">{{ tr('sectionDownloader') }}</div>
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

          <div class="drs-divider my-4" />
          <div class="drs-group-heading">{{ tr('sectionSecurity') }}</div>
          <v-row dense>
            <v-col cols="12" md="4">
              <v-switch v-model="cfgForm.enable_e2ee" :label="tr('configE2EE')" color="primary" density="compact" hide-details />
            </v-col>
            <v-col cols="12" md="4">
              <v-switch v-model="cfgForm.auto_remove_completed" :label="tr('configAutoRemove')" color="primary" density="compact" hide-details />
            </v-col>
            <v-col cols="12" md="4">
              <v-switch v-model="cfgForm.prefer_chinese_default" :label="tr('configPreferCn')" color="primary" density="compact" hide-details />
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
        </div>

        <div class="drs-divider" />
        <div class="drs-settings-footer">
          <button type="button" class="drs-ghost-btn" @click="openPreflight">
            <v-icon icon="mdi-shield-check-outline" size="16" aria-hidden="true" />
            <span>{{ tr('envCheck') }}</span>
          </button>
          <button
            type="button"
            class="drs-primary-btn"
            :class="{ 'w-100': isPhone }"
            :disabled="savingConfig"
            @click="saveConfig"
          >
            <v-icon icon="mdi-content-save-outline" size="16" aria-hidden="true" />
            <span>{{ tr('saveApplyBtn') }}</span>
          </button>
        </div>
      </div>
    </section>

    <!-- Download Dialog -->
    <v-dialog v-model="downloadDialog" :fullscreen="isPhone" max-width="560" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3 px-4">
          <span class="drs-dialog-title">{{ tr('dlDialogTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="downloadDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div class="drs-item-title mb-3 drs-wrap-anywhere">{{ downloadTarget?.title }}</div>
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
            <v-switch v-model="downloadForm.paused" :label="tr('pausedStart')" color="primary" density="compact" hide-details />
            <v-switch v-model="downloadForm.sequential" :label="tr('sequential')" color="primary" density="compact" hide-details />
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer">
          <v-btn variant="text" min-height="40" @click="downloadDialog = false">{{ tr('cancel') }}</v-btn>
          <v-spacer />
          <v-btn color="primary" variant="flat" min-height="40" :loading="submittingDownload" @click="submitDownload">
            {{ tr('confirmDownload') }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Delete-with-files Confirmation Dialog -->
    <v-dialog v-model="deleteConfirmDialog" max-width="460">
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="text-error drs-dialog-title py-3 px-4">{{ tr('confirmDeleteTitle') }}</v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div class="mb-2">{{ tr('confirmDeleteBody') }}</div>
          <div class="text-body-2 font-weight-medium drs-wrap-anywhere">{{ deleteConfirmTask?.name }}</div>
        </v-card-text>
        <v-card-actions class="drs-dialog-footer">
          <v-btn variant="text" min-height="40" @click="deleteConfirmDialog = false">{{ tr('cancel') }}</v-btn>
          <v-spacer />
          <v-btn color="error" variant="flat" min-height="40" @click="confirmDeleteWithFiles">{{ tr('confirmDeleteBtn') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Files Dialog -->
    <v-dialog v-model="filesDialog" :fullscreen="isPhone" max-width="640" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3 px-4">
          <span class="drs-dialog-title">{{ tr('filesTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="filesDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div v-if="isPhone" class="drs-sublist">
            <div v-for="f in taskFiles" :key="f.index" class="drs-sublist-row">
              <div class="text-body-2 drs-wrap-anywhere">{{ f.name }}</div>
              <div class="d-flex justify-space-between drs-muted drs-mono mt-1" style="font-size: 12px;">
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
          <v-btn variant="tonal" min-height="40" @click="filesDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Preflight Dialog -->
    <v-dialog v-model="preflightDialog" :fullscreen="isPhone" max-width="640" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3 px-4">
          <span class="drs-dialog-title">{{ tr('preflightTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="preflightDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div v-if="preflightLoading" class="text-center py-6 drs-muted">{{ tr('preflightRunning') }}</div>
          <div v-else class="drs-sublist">
            <div v-for="c in preflightChecks" :key="c.id" class="drs-sublist-row">
              <div class="d-flex align-center ga-2">
                <span
                  class="drs-dot"
                  :class="c.status === 'ok' ? 'drs-dot--ok' : c.status === 'warn' ? 'drs-dot--warn' : 'drs-dot--err'"
                />
                <span class="text-body-2 font-weight-medium">{{ c.title }}</span>
              </div>
              <div class="drs-muted mt-1" style="font-size: 13px; padding-left: 14px;">
                {{ c.detail }}
                <div v-if="c.hint" class="mt-1" style="font-size: 12px; opacity: 0.85;">{{ c.hint }}</div>
              </div>
            </div>
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer">
          <v-btn variant="tonal" min-height="40" :loading="preflightLoading" @click="runPreflight">{{ tr('preflightRerun') }}</v-btn>
          <v-spacer />
          <v-btn variant="text" min-height="40" @click="preflightDialog = false">{{ tr('close') }}</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Speed Test Dialog -->
    <v-dialog v-model="speedDialog" :fullscreen="isPhone" max-width="680" scrollable>
      <v-card rounded="lg" class="drs-dialog-card">
        <v-card-title class="d-flex align-center justify-space-between py-3 px-4">
          <span class="drs-dialog-title">{{ tr('speedTestTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="speedDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div class="drs-muted mb-3" style="font-size: 13px;">{{ tr('speedTestHint') }}</div>
          <div class="drs-speed-controls mb-3">
            <v-text-field v-model="probeKeyword" :label="tr('probeKeyword')" variant="outlined" density="compact" hide-details class="flex-grow-1" />
            <v-btn color="primary" min-height="40" :loading="speedLoading" @click="runSpeedTest">{{ tr('runSpeedTest') }}</v-btn>
          </div>
          <div v-if="speedResults.length > 0 && isPhone" class="drs-sublist">
            <div v-for="s in speedResults" :key="s.id" class="drs-sublist-row">
              <div class="d-flex align-center justify-space-between ga-2">
                <span class="text-body-2 font-weight-medium drs-wrap-anywhere">{{ s.name }}</span>
                <span class="drs-state-pill drs-mono">
                  <span class="drs-dot" :class="s.ok ? 'drs-dot--ok' : 'drs-dot--err'" />
                  {{ s.ok ? 'OK' : s.error || 'ERR' }}
                </span>
              </div>
              <div class="drs-muted drs-mono mt-1" style="font-size: 12px;">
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
                  <span class="drs-state-pill drs-mono">
                    <span class="drs-dot" :class="s.ok ? 'drs-dot--ok' : 'drs-dot--err'" />
                    {{ s.ok ? 'OK' : s.error || 'ERR' }}
                  </span>
                </td>
                <td class="text-right drs-mono">{{ s.count }}</td>
                <td class="text-right drs-mono">{{ s.ms }} ms</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer flex-wrap ga-2">
          <v-btn v-if="speedResults.some((x) => x.ok)" variant="tonal" min-height="40" @click="applyHealthyIndexers">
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
        <v-card-title class="d-flex align-center justify-space-between py-3 px-4">
          <span class="drs-dialog-title">{{ tr('wizardTitle') }}</span>
          <v-btn icon="mdi-close" variant="text" size="small" :aria-label="tr('close')" @click="wizardDialog = false" />
        </v-card-title>
        <v-divider />
        <v-card-text class="drs-dialog-body">
          <div class="d-flex flex-wrap ga-2 mb-4">
            <span class="drs-tag" :class="wizardStep === 1 ? 'drs-tag--accent' : wizardStep > 1 ? 'drs-tag--ok' : ''">
              {{ tr('wizardStep1') }}
            </span>
            <span class="drs-tag" :class="wizardStep === 2 ? 'drs-tag--accent' : wizardStep > 2 ? 'drs-tag--ok' : ''">
              {{ tr('wizardStep2') }}
            </span>
            <span class="drs-tag" :class="wizardStep === 3 ? 'drs-tag--accent' : ''">
              {{ tr('wizardStep3') }}
            </span>
          </div>

          <div v-if="wizardStep === 1">
            <div class="drs-muted mb-3" style="font-size: 13px;">{{ tr('wizardStep1Desc') }}</div>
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
            <div class="drs-muted mb-3" style="font-size: 13px;">{{ tr('wizardStep2Desc') }}</div>
            <v-select v-model="cfgForm.downloader_name" :items="downloaderSelectItems" item-title="title" item-value="value" :label="tr('dlInstance')" variant="outlined" density="comfortable" class="mb-2" />
            <v-text-field v-model="cfgForm.default_save_path" :label="tr('savePath')" placeholder="/downloads/direct" variant="outlined" density="comfortable" class="mb-2" />
            <v-text-field v-model="cfgForm.default_tag" :label="tr('tagLabel')" variant="outlined" density="comfortable" class="mb-2" />
            <v-switch v-model="cfgForm.auto_remove_completed" :label="tr('configAutoRemove')" color="primary" density="compact" hide-details />
          </div>

          <div v-else>
            <div class="drs-muted mb-3" style="font-size: 13px;">{{ tr('wizardStep3Desc') }}</div>
            <v-btn color="primary" variant="flat" min-height="40" prepend-icon="mdi-shield-check-outline" :loading="savingConfig || preflightLoading" class="mb-3" @click="wizardSaveAndCheck">
              {{ tr('wizardSaveCheck') }}
            </v-btn>
            <div v-if="preflightChecks.length > 0" class="drs-sublist">
              <div v-for="c in preflightChecks" :key="c.id" class="drs-sublist-row">
                <div class="d-flex align-center ga-2">
                  <span class="drs-dot" :class="c.status === 'ok' ? 'drs-dot--ok' : c.status === 'warn' ? 'drs-dot--warn' : 'drs-dot--err'" />
                  <span class="text-body-2 font-weight-medium">{{ c.title }}</span>
                </div>
                <div class="drs-muted mt-1" style="font-size: 12px; padding-left: 14px;">{{ c.detail }}</div>
              </div>
            </div>
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions class="drs-dialog-footer">
          <v-btn v-if="wizardStep > 1" variant="text" min-height="40" @click="wizardStep -= 1">{{ tr('wizardBack') }}</v-btn>
          <v-spacer />
          <v-btn v-if="wizardStep < 3" color="primary" variant="flat" min-height="40" @click="wizardStep += 1">{{ tr('wizardNext') }}</v-btn>
          <v-btn v-else color="primary" variant="flat" min-height="40" @click="finishWizard">{{ tr('wizardDone') }}</v-btn>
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
const isNarrowPhone = computed(() => containerWidth.value < 350)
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

function isTaskPaused(state) {
  const s = String(state || '').toLowerCase()
  return s.includes('pause') || s.includes('stopped')
}

function taskStateDotClass(state) {
  const s = String(state || '').toLowerCase()
  if (s.includes('error') || s.includes('missing')) return 'drs-dot--err'
  if (isTaskPaused(s)) return 'drs-dot--muted'
  if (s.includes('stalled')) return 'drs-dot--warn'
  if (s.includes('downloading') || s.includes('uploading') || s.includes('forced')) return 'drs-dot--ok'
  return 'drs-dot--muted'
}

function seederClass(seeders) {
  const n = Number(seeders || 0)
  if (n >= 20) return 'is-high'
  if (n >= 5) return 'is-mid'
  return 'is-low'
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
const showFilters = ref(false)
const showStatsDetail = ref(false)
const searching = ref(false)
const results = ref([])
const searchMeta = ref(null)
const localFilter = ref('')
const fileTypeFilter = ref('all')
const onlyChinese = ref(false)

const filterSummaryText = computed(() => {
  const sortMap = {
    seeders: tr('sortShortSeeders'),
    size: tr('sortShortSize'),
    pubdate: tr('sortShortDate'),
  }
  const parts = [sortMap[sortBy.value] || tr('sortShortSeeders')]
  if (Number(minSeeders.value || 0) > 0) {
    parts.push(`≥${Number(minSeeders.value)}`)
  }
  if (preferChinese.value) {
    parts.push(locale.value === 'zh' ? '中文优先' : 'CN')
  }
  parts.push(`${selectedIndexers.value.length}${tr('indexersUnit')}`)
  return parts.join(' · ')
})

const hasCustomFilters = computed(() => {
  return sortBy.value !== 'seeders' || Number(minSeeders.value || 0) > 0 || !preferChinese.value
})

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

const chineseCount = computed(() => results.value.filter((x) => x.is_chinese).length)

const availableFileTypes = computed(() => {
  const counts = {}
  for (const r of results.value) {
    const code = r.file_type || 'other'
    counts[code] = (counts[code] || 0) + 1
  }
  const items = [{ code: 'all', label: tr('allTypes'), count: results.value.length }]
  for (const [code, count] of Object.entries(counts)) {
    items.push({ code, label: fileTypeLabel(code), count })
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
  showFilters.value = false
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
  --drs-surface: rgb(var(--v-theme-surface));
  --drs-border: rgba(var(--v-theme-on-surface), 0.09);
  --drs-border-strong: rgba(var(--v-theme-on-surface), 0.16);
  --drs-raised: rgba(var(--v-theme-on-surface), 0.04);
  --drs-hover: rgba(var(--v-theme-on-surface), 0.08);
  --drs-fg: rgba(var(--v-theme-on-surface), 0.96);
  --drs-fg-2: rgba(var(--v-theme-on-surface), 0.72);
  --drs-fg-3: rgba(var(--v-theme-on-surface), 0.52);
  --drs-accent: rgb(var(--v-theme-primary));
  --drs-on-accent: rgb(var(--v-theme-on-primary));
  --drs-accent-soft: rgba(var(--v-theme-primary), 0.12);
  --drs-ok: #4cc38a;
  --drs-warn: #d9a036;
  --drs-err: #e5484d;
  --drs-ease: cubic-bezier(0.22, 1, 0.36, 1);

  container: drs-root / inline-size;
  inline-size: 100%;
  max-inline-size: 100%;
  min-inline-size: 0;
  padding: 12px;
  padding-bottom: max(96px, calc(84px + env(safe-area-inset-bottom, 0px)));
  box-sizing: border-box;
  font-family: 'Noto Sans SC', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', system-ui, -apple-system, sans-serif;
  color: var(--drs-fg);
  line-height: 1.55;
  letter-spacing: 0;
  line-break: strict;
  overflow-wrap: break-word;
}

.drs-mono {
  font-family: 'JetBrains Mono', 'SF Mono', ui-monospace, Menlo, monospace;
  font-variant-numeric: tabular-nums;
}

.drs-muted {
  color: var(--drs-fg-3);
}

.drs-text-xs {
  font-size: 12px;
}

.drs-sep {
  opacity: 0.38;
  user-select: none;
}

.drs-wrap-anywhere {
  overflow-wrap: anywhere;
  word-break: break-word;
}

.drs-divider {
  block-size: 1px;
  background: var(--drs-border);
}

/* Surface Panels */
.drs-panel {
  background: var(--drs-surface);
  border: 1px solid var(--drs-border);
  border-radius: 14px;
  max-inline-size: 100%;
  min-inline-size: 0;
  overflow: hidden;
}

.drs-tab-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-inline-size: 100%;
  min-inline-size: 0;
}

/* Status Dots */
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
.drs-dot--accent { background: var(--drs-accent); }
.drs-dot--muted { background: var(--drs-fg-3); opacity: 0.55; }

/* Unified Compact Shell Header */
.drs-shell-header {
  margin-bottom: 12px;
}

.drs-header-main {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  min-inline-size: 0;
}

.drs-brand {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  min-inline-size: 0;
  flex: 1 1 auto;
}

.drs-brand-mark {
  margin-top: 3px;
  color: var(--drs-fg-2);
  flex-shrink: 0;
}

.drs-brand-copy {
  min-inline-size: 0;
}

.drs-title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 12px;
}

.drs-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  line-height: 1.3;
  letter-spacing: -0.01em;
  color: var(--drs-fg);
}

.drs-status-inline {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  line-height: 1.3;
  color: var(--drs-fg-3);
}

.drs-status-mobile {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  padding: 0 16px 10px;
  font-size: 12px;
  line-height: 1.3;
  color: var(--drs-fg-3);
}

.drs-status-item {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  white-space: nowrap;
}

.drs-header-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

/* Integrated Navigation Tabs */
.drs-nav-tabs {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 0 12px;
  border-top: 1px solid var(--drs-border);
  overflow-x: auto;
  scrollbar-width: none;
}

.drs-nav-tabs::-webkit-scrollbar {
  display: none;
}

.drs-nav-tab {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-block-size: 40px;
  padding: 0 12px;
  border: none;
  background: transparent;
  color: var(--drs-fg-3);
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  cursor: pointer;
  transition: color 140ms var(--drs-ease);
}

.drs-nav-tab:hover {
  color: var(--drs-fg);
}

.drs-nav-tab.is-active {
  color: var(--drs-fg);
}

.drs-nav-tab.is-active::after {
  content: '';
  position: absolute;
  inset-inline: 10px;
  inset-block-end: 0;
  block-size: 2px;
  background: var(--drs-accent);
  border-radius: 2px 2px 0 0;
}

.drs-tab-count {
  font-size: 12px;
  color: var(--drs-fg-3);
  padding: 1px 6px;
  border-radius: 4px;
  background: var(--drs-raised);
}

.drs-nav-tab.is-active .drs-tab-count {
  color: var(--drs-fg-2);
}

/* Buttons */
.drs-primary-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-block-size: 40px;
  padding: 0 16px;
  border: 1px solid transparent;
  border-radius: 8px;
  background: var(--drs-accent);
  color: var(--drs-on-accent);
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  cursor: pointer;
  transition: opacity 140ms var(--drs-ease), transform 140ms var(--drs-ease);
}

.drs-primary-btn:hover:not(:disabled) {
  opacity: 0.9;
}

.drs-primary-btn:active:not(:disabled) {
  transform: scale(0.98);
}

.drs-primary-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.drs-ghost-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-block-size: 32px;
  padding: 0 10px;
  border: 1px solid var(--drs-border);
  border-radius: 8px;
  background: var(--drs-raised);
  color: var(--drs-fg-2);
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
  cursor: pointer;
  transition: background-color 140ms var(--drs-ease), color 140ms var(--drs-ease), border-color 140ms var(--drs-ease), transform 140ms var(--drs-ease);
}

.drs-ghost-btn:hover:not(:disabled) {
  background: var(--drs-hover);
  color: var(--drs-fg);
}

.drs-ghost-btn:active:not(:disabled) {
  transform: scale(0.98);
}

.drs-ghost-btn.is-active {
  border-color: var(--drs-border-strong);
  color: var(--drs-fg);
  background: var(--drs-hover);
}

.drs-btn-sm {
  min-block-size: 32px;
  padding: 0 10px;
  font-size: 12px;
}

.drs-lang-btn {
  min-inline-size: 36px;
}

.drs-btn-warn {
  color: var(--drs-warn);
}

.drs-icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  inline-size: 40px;
  block-size: 40px;
  flex: 0 0 40px;
  border: 1px solid var(--drs-border);
  border-radius: 8px;
  background: var(--drs-raised);
  color: var(--drs-fg-2);
  text-decoration: none;
  cursor: pointer;
  transition: background-color 140ms var(--drs-ease), color 140ms var(--drs-ease), transform 140ms var(--drs-ease);
}

.drs-icon-btn:hover {
  background: var(--drs-hover);
  color: var(--drs-fg);
}

.drs-icon-btn:active {
  transform: scale(0.96);
}

.drs-icon-btn--sm {
  inline-size: 32px;
  block-size: 32px;
  flex: 0 0 32px;
}

.drs-text-link {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 0;
  border: none;
  background: transparent;
  color: var(--drs-fg-3);
  font-size: 12px;
  cursor: pointer;
  transition: color 140ms var(--drs-ease);
}

.drs-text-link:hover {
  color: var(--drs-fg);
}

/* Search Panel */
.drs-search-panel {
  display: flex;
  flex-direction: column;
}

.drs-search-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 12px 8px;
}

.drs-search-box {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1 1 auto;
  min-inline-size: 0;
  block-size: 44px;
  padding: 0 12px;
  border: 1px solid var(--drs-border-strong);
  border-radius: 8px;
  background: var(--drs-raised);
  transition: border-color 140ms var(--drs-ease);
}

.drs-search-box:focus-within {
  border-color: var(--drs-accent);
}

.drs-search-ico {
  color: var(--drs-fg-3);
  flex-shrink: 0;
}

.drs-search-native,
.drs-local-native {
  flex: 1 1 auto;
  min-inline-size: 0;
  block-size: 100%;
  border: none;
  outline: none;
  background: transparent;
  color: var(--drs-fg);
  font-family: inherit;
  font-size: 14px;
  line-height: 1.4;
  appearance: none;
  -webkit-appearance: none;
}

.drs-search-native::placeholder,
.drs-local-native::placeholder {
  color: var(--drs-fg-3);
}

.drs-search-native::-webkit-search-cancel-button,
.drs-local-native::-webkit-search-cancel-button {
  display: none;
}

.drs-clear-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  inline-size: 24px;
  block-size: 24px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: var(--drs-fg-3);
  cursor: pointer;
}

.drs-clear-btn:hover {
  color: var(--drs-fg);
  background: var(--drs-hover);
}

.drs-search-submit {
  flex: 0 0 auto;
  min-block-size: 44px;
  min-inline-size: 72px;
}

/* Category Strip */
.drs-cat-bar {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 0 12px 8px;
  overflow-x: auto;
  scrollbar-width: none;
  -webkit-overflow-scrolling: touch;
}

.drs-cat-bar::-webkit-scrollbar {
  display: none;
}

.drs-cat-btn {
  flex: 0 0 auto;
  min-block-size: 32px;
  padding: 0 10px;
  border: 1px solid transparent;
  border-radius: 6px;
  background: transparent;
  color: var(--drs-fg-3);
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  cursor: pointer;
  transition: background-color 140ms var(--drs-ease), color 140ms var(--drs-ease), border-color 140ms var(--drs-ease);
}

.drs-cat-btn:hover {
  color: var(--drs-fg);
  background: var(--drs-raised);
}

.drs-cat-btn.is-active {
  color: var(--drs-fg);
  background: var(--drs-accent-soft);
  border-color: rgba(var(--v-theme-primary), 0.35);
}

/* Filter Summary Bar */
.drs-filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 12px;
  border-top: 1px solid var(--drs-border);
}

.drs-filter-toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-block-size: 32px;
  min-inline-size: 0;
  padding: 0 8px;
  margin-inline-start: -8px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: var(--drs-fg-2);
  font-size: 12px;
  cursor: pointer;
  transition: background-color 140ms var(--drs-ease), color 140ms var(--drs-ease);
}

.drs-filter-toggle:hover,
.drs-filter-toggle.is-open {
  background: var(--drs-raised);
  color: var(--drs-fg);
}

.drs-filter-label {
  font-weight: 500;
  flex-shrink: 0;
}

.drs-filter-summary {
  color: var(--drs-fg-3);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.drs-chev {
  color: var(--drs-fg-3);
  flex-shrink: 0;
}

/* Local Filter Input */
.drs-local-box {
  display: flex;
  align-items: center;
  gap: 6px;
  block-size: 32px;
  inline-size: 220px;
  padding: 0 10px;
  border: 1px solid var(--drs-border);
  border-radius: 8px;
  background: var(--drs-raised);
}

.drs-local-box:focus-within {
  border-color: var(--drs-accent);
}

.drs-local-box--mobile {
  inline-size: 100%;
  block-size: 40px;
}

.drs-local-native {
  font-size: 13px;
}

/* Host-CSS-Immune Filter Drawer & Custom Controls */
.drs-filter-drawer {
  padding: 12px;
  border-top: 1px solid var(--drs-border);
  background: rgba(var(--v-theme-on-surface), 0.02);
}

.drs-filter-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.drs-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-inline-size: 0;
}

.drs-field-toggle {
  grid-column: 1 / -1;
}

.drs-field-label {
  font-size: 12px;
  font-weight: 500;
  line-height: 1.2;
  color: var(--drs-fg-3);
}

.drs-select-wrap {
  position: relative;
  display: flex;
  align-items: center;
  inline-size: 100%;
  min-inline-size: 0;
}

.drs-control {
  box-sizing: border-box;
  display: block;
  inline-size: 100%;
  min-inline-size: 0;
  block-size: 40px;
  padding: 0 12px;
  border: 1px solid var(--drs-border-strong);
  border-radius: 8px;
  background: var(--drs-surface);
  color: var(--drs-fg);
  font-family: inherit;
  font-size: 13px;
  line-height: 1.4;
  outline: none;
  appearance: none;
  -webkit-appearance: none;
  transition: border-color 140ms var(--drs-ease);
}

.drs-control:focus {
  border-color: var(--drs-accent);
}

.drs-select {
  padding-inline-end: 32px;
  cursor: pointer;
}

.drs-select option {
  background: var(--drs-surface);
  color: var(--drs-fg);
}

.drs-select-chev {
  position: absolute;
  inset-inline-end: 10px;
  pointer-events: none;
  color: var(--drs-fg-3);
}

.drs-switch-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  align-self: flex-start;
  min-block-size: 36px;
  padding: 0 10px;
  border: 1px solid var(--drs-border-strong);
  border-radius: 8px;
  background: var(--drs-surface);
  color: var(--drs-fg-2);
  font-size: 13px;
  cursor: pointer;
  transition: border-color 140ms var(--drs-ease), color 140ms var(--drs-ease);
}

.drs-switch-pill.is-on {
  border-color: rgba(76, 195, 138, 0.45);
  color: var(--drs-fg);
}

.drs-switch-track {
  position: relative;
  display: inline-block;
  inline-size: 28px;
  block-size: 16px;
  border-radius: 99px;
  background: rgba(var(--v-theme-on-surface), 0.18);
  transition: background-color 140ms var(--drs-ease);
}

.drs-switch-pill.is-on .drs-switch-track {
  background: var(--drs-ok);
}

.drs-switch-thumb {
  position: absolute;
  inset-block-start: 2px;
  inset-inline-start: 2px;
  inline-size: 12px;
  block-size: 12px;
  border-radius: 50%;
  background: #ffffff;
  transition: transform 140ms var(--drs-ease);
}

.drs-switch-pill.is-on .drs-switch-thumb {
  transform: translateX(12px);
}

.drs-indexer-section {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--drs-border);
}

.drs-indexer-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.drs-idx-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.drs-idx-tag {
  min-block-size: 28px;
  padding: 0 10px;
  border: 1px solid var(--drs-border);
  border-radius: 6px;
  background: var(--drs-surface);
  color: var(--drs-fg-3);
  font-size: 12px;
  cursor: pointer;
  transition: background-color 140ms var(--drs-ease), color 140ms var(--drs-ease), border-color 140ms var(--drs-ease);
}

.drs-idx-tag.is-selected {
  color: var(--drs-fg);
  background: var(--drs-accent-soft);
  border-color: rgba(var(--v-theme-primary), 0.45);
}

/* Results Toolbar (Meta + Type Tabs) */
.drs-results-toolbar {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 0 4px;
}

.drs-meta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.drs-meta-line {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--drs-fg-3);
}

.drs-meta-kw {
  color: var(--drs-fg-2);
  font-weight: 500;
}

.drs-stats-detail {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding: 8px 10px;
  border: 1px solid var(--drs-border);
  border-radius: 8px;
  background: var(--drs-surface);
}

.drs-stat-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: var(--drs-fg-3);
  padding: 2px 6px;
  border-radius: 4px;
  background: var(--drs-raised);
}

.drs-stat-chip.is-ok { color: var(--drs-fg-2); }
.drs-stat-chip.is-err { color: var(--drs-err); }

.drs-type-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-inline-size: 0;
}

.drs-type-scroll {
  display: flex;
  align-items: center;
  gap: 4px;
  overflow-x: auto;
  scrollbar-width: none;
  min-inline-size: 0;
}

.drs-type-scroll::-webkit-scrollbar {
  display: none;
}

.drs-type-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  flex: 0 0 auto;
  min-block-size: 28px;
  padding: 0 8px;
  border: 1px solid transparent;
  border-radius: 6px;
  background: transparent;
  color: var(--drs-fg-3);
  font-size: 12px;
  white-space: nowrap;
  cursor: pointer;
}

.drs-type-btn:hover {
  color: var(--drs-fg);
}

.drs-type-btn.is-active {
  color: var(--drs-fg);
  background: var(--drs-raised);
  border-color: var(--drs-border-strong);
}

.drs-type-cnt {
  opacity: 0.7;
  font-size: 11px;
}

.drs-cn-toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex: 0 0 auto;
  min-block-size: 28px;
  padding: 0 10px;
  border: 1px solid var(--drs-border);
  border-radius: 6px;
  background: var(--drs-surface);
  color: var(--drs-fg-3);
  font-size: 12px;
  white-space: nowrap;
  cursor: pointer;
}

.drs-cn-toggle.is-active {
  color: var(--drs-fg);
  border-color: rgba(76, 195, 138, 0.45);
}

/* Instrument Rows (H5 Two-Row Cards) */
.drs-list {
  display: flex;
  flex-direction: column;
}

.drs-row-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--drs-border);
  min-inline-size: 0;
}

.drs-row-card:last-child {
  border-bottom: none;
}

.drs-row-body {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-inline-size: 0;
}

.drs-item-title {
  font-size: 15px;
  font-weight: 600;
  line-height: 1.45;
  color: var(--drs-fg);
  overflow-wrap: break-word;
  word-break: break-word;
}

.drs-item-title-desktop {
  font-size: 14px;
  font-weight: 500;
  line-height: 1.45;
  color: var(--drs-fg);
  overflow-wrap: break-word;
  word-break: break-word;
}

.drs-meta-ruler {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  line-height: 1.4;
  color: var(--drs-fg-2);
}

.drs-meta-ruler-sm {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
  font-size: 12px;
}

.drs-size-val {
  color: var(--drs-fg);
  font-weight: 500;
}

.drs-seed-val {
  font-weight: 600;
}

.drs-seed-val.is-high { color: var(--drs-ok); }
.drs-seed-val.is-mid { color: var(--drs-warn); }
.drs-seed-val.is-low { color: var(--drs-fg-3); }

.drs-quiet-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 2px;
}

.drs-tag {
  display: inline-flex;
  align-items: center;
  padding: 1px 6px;
  border: 1px solid var(--drs-border);
  border-radius: 4px;
  background: var(--drs-raised);
  color: var(--drs-fg-2);
  font-size: 11px;
  line-height: 1.5;
  white-space: nowrap;
}

.drs-tag--ok {
  color: var(--drs-ok);
  border-color: rgba(76, 195, 138, 0.35);
  background: rgba(76, 195, 138, 0.08);
}

.drs-tag--accent {
  color: var(--drs-accent);
  border-color: rgba(var(--v-theme-primary), 0.35);
  background: var(--drs-accent-soft);
}

.drs-row-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px solid var(--drs-border);
}

.drs-row-primary {
  flex: 1 1 auto;
  min-block-size: 40px;
}

/* Downloads Toolbar & Cards */
.drs-tasks-toolbar {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 12px 16px;
}

.drs-tasks-selects {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.drs-tasks-meta-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.drs-speed-readout {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--drs-fg-2);
}

.drs-tasks-btns {
  display: flex;
  align-items: center;
  gap: 6px;
}

.drs-task-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.drs-state-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  flex-shrink: 0;
  font-size: 12px;
  color: var(--drs-fg-2);
  padding: 2px 8px;
  border: 1px solid var(--drs-border);
  border-radius: 6px;
  background: var(--drs-raised);
  white-space: nowrap;
}

.drs-progress-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.drs-progress-track {
  flex: 1 1 auto;
  block-size: 4px;
  border-radius: 99px;
  background: rgba(var(--v-theme-on-surface), 0.12);
  overflow: hidden;
}

.drs-progress-fill {
  block-size: 100%;
  background: var(--drs-accent);
  border-radius: 99px;
  transition: width 220ms var(--drs-ease);
}

.drs-progress-pct {
  font-size: 12px;
  font-weight: 500;
  color: var(--drs-fg-2);
  min-inline-size: 42px;
  text-align: right;
  flex-shrink: 0;
}

.drs-task-path {
  font-size: 12px;
  color: var(--drs-fg-3);
  overflow-wrap: anywhere;
  word-break: break-word;
}

.drs-task-action-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px solid var(--drs-border);
}

.drs-task-main-btn {
  flex: 1 1 auto;
  min-block-size: 40px;
  color: var(--drs-fg);
}

.drs-task-sub-btn {
  flex: 0 0 auto;
  min-block-size: 40px;
  padding: 0 12px;
}

/* Desktop Precision Table */
.drs-table-wrap {
  overflow-x: auto;
  max-inline-size: 100%;
}

.drs-table {
  inline-size: 100%;
  border-collapse: collapse;
}

.drs-table thead {
  position: sticky;
  inset-block-start: 0;
  z-index: 1;
}

.drs-table th {
  text-align: left;
  font-size: 12px;
  font-weight: 500;
  color: var(--drs-fg-3);
  padding: 10px 16px;
  border-bottom: 1px solid var(--drs-border-strong);
  background: var(--drs-surface);
  white-space: nowrap;
}

.drs-table td {
  padding: 12px 16px;
  border-bottom: 1px solid var(--drs-border);
  vertical-align: middle;
}

.drs-table tbody tr:last-child td {
  border-bottom: none;
}

.drs-table tbody tr:hover td {
  background: var(--drs-raised);
}

.drs-table-actions {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 6px;
}

/* Empty State */
.drs-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 40px 16px;
  text-align: center;
}

.drs-empty-ico {
  color: var(--drs-fg-3);
  opacity: 0.6;
}

.drs-empty-text {
  font-size: 13px;
  color: var(--drs-fg-3);
  max-inline-size: 360px;
}

.drs-empty-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  margin-top: 4px;
}

.drs-sample-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 12px;
  margin-top: 4px;
}

.drs-sample-btn {
  min-block-size: 28px;
  padding: 0 10px;
  border: 1px solid var(--drs-border);
  border-radius: 6px;
  background: var(--drs-raised);
  color: var(--drs-fg-2);
  font-size: 12px;
  cursor: pointer;
  transition: background-color 140ms var(--drs-ease), color 140ms var(--drs-ease);
}

.drs-sample-btn:hover {
  background: var(--drs-hover);
  color: var(--drs-fg);
}

/* Settings */
.drs-settings-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
}

.drs-section-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--drs-fg);
}

.drs-settings-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

.drs-settings-body {
  padding: 16px;
}

.drs-notice {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 10px 12px;
  border: 1px solid var(--drs-border);
  border-radius: 8px;
  background: var(--drs-raised);
  color: var(--drs-fg-2);
  font-size: 13px;
  line-height: 1.5;
}

.drs-group-heading {
  font-size: 12px;
  font-weight: 600;
  color: var(--drs-fg-2);
  margin-bottom: 10px;
}

.drs-settings-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 12px 16px;
}

/* Dialogs */
.drs-dialog-card {
  display: flex;
  flex-direction: column;
  max-block-size: 100dvh;
  font-family: 'Noto Sans SC', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', system-ui, -apple-system, sans-serif;
  line-break: strict;
}

.drs-dialog-title {
  font-size: 15px;
  font-weight: 600;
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
  border-bottom: 1px solid var(--drs-border);
}

.drs-sublist-row:last-child {
  border-bottom: none;
}

/* Responsive Focus Rings */
.drs-root button:focus-visible,
.drs-root a:focus-visible {
  outline: 2px solid var(--drs-accent);
  outline-offset: 2px;
}

/* Container Query Breakpoints */
@container drs-root (inline-size >= 600px) {
  .drs-root {
    padding: 16px;
    padding-bottom: 32px;
  }

  .drs-filter-grid {
    grid-template-columns: minmax(180px, 220px) minmax(120px, 160px) auto;
    align-items: end;
  }

  .drs-field-toggle {
    grid-column: auto;
  }

  .drs-tasks-selects {
    grid-template-columns: repeat(2, minmax(180px, 220px));
  }
}

@container drs-root (inline-size >= 820px) {
  .drs-root {
    padding: 20px 24px 32px;
  }

  .drs-search-row {
    padding: 14px 16px 10px;
  }

  .drs-cat-bar {
    padding: 0 16px 10px;
  }

  .drs-filter-bar {
    padding: 8px 16px;
  }

  .drs-filter-drawer {
    padding: 14px 16px;
  }

  .drs-search-submit {
    min-inline-size: 96px;
  }

  .drs-tasks-toolbar {
    flex-direction: row;
    align-items: flex-end;
    justify-content: space-between;
  }

  .drs-tasks-meta-bar {
    justify-content: flex-end;
    padding-bottom: 4px;
  }
}
</style>
