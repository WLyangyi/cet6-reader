<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { BadgeCheck, ChevronDown, Search, Star } from 'lucide-vue-next'
import type { ExpansionGroup, VocabSource } from '../api'
import AudioButton from '../components/AudioButton.vue'
import ExpansionGroups from '../components/ExpansionGroups.vue'
import { useSettingsStore } from '../stores/settings'
import { useVocabStore, type VocabFilter } from '../stores/vocab'

const store = useVocabStore()
const settings = useSettingsStore()

const expandedGroups = ref<Set<string>>(new Set())
const expandedSources = ref<Set<string>>(new Set())

const filters: Array<{ value: VocabFilter; label: string }> = [
  { value: 'all', label: '全部' },
  { value: 'starred', label: '已收藏' },
  { value: 'unmastered', label: '未掌握' },
  { value: 'mastered', label: '已掌握' },
]

const TYPE_LABELS: Record<string, string> = {
  word: '单词',
  collocation: '搭配',
  phrasal_verb: '短语动词',
}

const groupsMap = computed<Record<string, ExpansionGroup[]>>(() => {
  const map: Record<string, ExpansionGroup[]> = {}
  for (const item of store.items) {
    const groups: ExpansionGroup[] = []
    const seen = new Set<string>()
    for (const source of item.sources) {
      for (const group of source.expansion_groups ?? []) {
        const key = `${group.kind}|${group.title}`
        if (seen.has(key)) continue
        seen.add(key)
        groups.push(group)
      }
    }
    map[item.term_key] = groups
  }
  return map
})

function toggleGroup(key: string): void {
  if (expandedGroups.value.has(key)) expandedGroups.value.delete(key)
  else expandedGroups.value.add(key)
}

function toggleSources(key: string): void {
  if (expandedSources.value.has(key)) expandedSources.value.delete(key)
  else expandedSources.value.add(key)
}

function sourceLink(source: VocabSource) {
  if (source.origin === 'translation') {
    return {
      name: 'translation-topic',
      params: { id: source.topic_id ?? '' },
      query: { example: source.example_id ?? '' },
    }
  }
  return {
    name: 'reader',
    params: { id: source.article_id },
    query: { sentence: source.sentence_id },
  }
}

function sourceTitle(source: VocabSource): string {
  if (source.origin === 'translation') {
    return `翻译 · ${source.topic_title || source.article_title}`
  }
  return source.article_title_zh || source.article_title
}

function typeLabel(type: string): string {
  return TYPE_LABELS[type] ?? type
}

onMounted(() => {
  void store.load(true)
})
</script>

<template>
  <div class="vocab-page">
    <header class="vocab-head">
      <div>
        <p class="eyebrow">VOCABULARY</p>
        <h1 class="display">词汇本</h1>
        <p class="subtitle">跨文章汇总。同一个词的不同语境义并列展示，扩展笔记按类型归档。</p>
      </div>

      <div class="stats-row">
        <div class="stat-card">
          <strong>{{ store.stats.total }}</strong>
          <span>词条</span>
        </div>
        <div class="stat-card">
          <strong>{{ store.stats.mastered }}</strong>
          <span>已掌握</span>
        </div>
        <div class="stat-card">
          <strong>{{ store.stats.starred }}</strong>
          <span>已收藏</span>
        </div>
      </div>
    </header>

    <div class="toolbar">
      <div class="search-wrap">
        <Search :size="15" />
        <input v-model="store.query" class="field search-input" placeholder="搜索单词、英文释义或中文提示" />
      </div>
      <div class="filter-tabs">
        <button
          v-for="item in filters"
          :key="item.value"
          type="button"
          class="filter-btn"
          :class="{ 'is-active': store.filter === item.value }"
          @click="store.filter = item.value"
        >
          {{ item.label }}
        </button>
      </div>
    </div>

    <div v-if="store.error" class="error-box">{{ store.error }}</div>

    <div v-if="store.loading" class="vocab-grid">
      <div v-for="index in 4" :key="index" class="vocab-card card skeleton-card">
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line"></div>
        <div class="skeleton-line short"></div>
      </div>
    </div>

    <div v-else-if="store.filtered.length === 0" class="empty card">
      <Star :size="24" />
      <h3 class="display">这里还没有词</h3>
      <p>换一个筛选条件，或先去文章里收藏几个词。</p>
    </div>

    <div v-else class="vocab-grid">
      <article v-for="item in store.filtered" :key="item.term_key" class="vocab-card card">
        <header class="vocab-card__head">
          <div class="term-block">
            <h3 class="term">{{ item.term }}</h3>
            <div class="term-meta">
              <span v-if="item.ipa" class="ipa">{{ item.ipa }}</span>
              <span class="type">{{ typeLabel(item.type) }}</span>
              <AudioButton :text="item.term" :size="13" />
            </div>
          </div>

          <div class="card-actions">
            <button
              type="button"
              class="icon-btn"
              :class="{ 'is-warm': item.state.starred }"
              aria-label="收藏"
              @click="store.setStarred(item.term_key, !item.state.starred)"
            >
              <Star :size="13" :fill="item.state.starred ? 'currentColor' : 'none'" />
            </button>
            <button
              type="button"
              class="icon-btn"
              :class="{ 'is-on': item.state.mastered }"
              aria-label="标记已掌握"
              @click="store.setMastered(item.term_key, !item.state.mastered)"
            >
              <BadgeCheck :size="13" />
            </button>
          </div>
        </header>

        <p class="meaning">{{ item.sources[0].meaning_in_context }}</p>
        <p v-if="settings.zhHints && item.sources[0].zh_hint" class="zh">
          {{ item.sources[0].zh_hint }}
        </p>

        <div class="source-row">
          <RouterLink :to="sourceLink(item.sources[0])" class="source-link">
            来自 {{ sourceTitle(item.sources[0]) }}
          </RouterLink>
          <button
            v-if="item.sources.length > 1"
            type="button"
            class="text-btn"
            @click="toggleSources(item.term_key)"
          >
            {{ item.sources.length }} 个语境
          </button>
        </div>

        <div v-if="expandedSources.has(item.term_key)" class="source-list">
          <div
            v-for="source in item.sources"
            :key="`${source.origin ?? 'article'}-${source.article_id}-${source.sentence_id}-${source.example_id ?? ''}`"
            class="source-item"
          >
            <RouterLink :to="sourceLink(source)" class="source-link">
              {{ sourceTitle(source) }}
            </RouterLink>
            <p v-if="source.origin === 'translation' && source.source_zh" class="source-translation">
              {{ source.source_zh }}
            </p>
            <p class="source-meaning">{{ source.meaning_in_context }}</p>
            <p v-if="settings.zhHints && source.zh_hint" class="source-zh">{{ source.zh_hint }}</p>
          </div>
        </div>

        <div v-if="groupsMap[item.term_key]?.length" class="expansion-block">
          <button
            type="button"
            class="expand-chip"
            :class="{ 'is-open': expandedGroups.has(item.term_key) }"
            @click="toggleGroup(item.term_key)"
          >
            + 扩展 {{ groupsMap[item.term_key].length }}
            <ChevronDown :size="12" />
          </button>
          <ExpansionGroups
            v-if="expandedGroups.has(item.term_key)"
            :groups="groupsMap[item.term_key]"
          />
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.vocab-page {
  display: flex;
  flex-direction: column;
  gap: 26px;
}

.vocab-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
}

.vocab-head h1 {
  margin: 10px 0 6px;
  font-size: clamp(32px, 4vw, 46px);
  line-height: 1.08;
}

.subtitle {
  max-width: 520px;
  margin: 0;
  color: var(--text-2);
  font-size: 13px;
  line-height: 1.7;
}

.stats-row {
  display: flex;
  gap: 10px;
}

.stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 78px;
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: rgba(16, 29, 48, 0.55);
}

.stat-card strong {
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 600;
  line-height: 1;
}

.stat-card span {
  margin-top: 4px;
  color: var(--muted);
  font-size: 10.5px;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}

.search-wrap {
  position: relative;
  flex: 1 1 280px;
  max-width: 420px;
}

.search-wrap svg {
  position: absolute;
  top: 50%;
  left: 12px;
  color: var(--muted);
  transform: translateY(-50%);
  pointer-events: none;
}

.search-input {
  padding-left: 36px;
  font-size: 12.5px;
}

.filter-tabs {
  display: flex;
  gap: 4px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: rgba(16, 29, 48, 0.55);
}

.filter-btn {
  padding: 7px 13px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--text-2);
  font-size: 12px;
  transition: color 0.18s ease, background 0.18s ease;
}

.filter-btn:hover {
  color: var(--text);
}

.filter-btn.is-active {
  color: #041018;
  background: linear-gradient(135deg, rgba(62, 224, 198, 0.95), rgba(122, 162, 255, 0.9));
  font-weight: 650;
}

.vocab-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.vocab-card {
  display: flex;
  flex-direction: column;
  padding: 20px;
  transition: transform 0.2s ease, border-color 0.2s ease;
}

.vocab-card:hover {
  transform: translateY(-2px);
  border-color: rgba(62, 224, 198, 0.24);
}

.vocab-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}

.term-block {
  min-width: 0;
}

.term {
  margin: 0;
  color: var(--accent);
  font-family: var(--font-display);
  font-size: 22px;
  font-weight: 600;
  line-height: 1.2;
}

.term-meta {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 4px;
  color: var(--muted);
  font-size: 10.5px;
}

.ipa {
  font-family: var(--font-mono);
}

.type {
  padding: 2px 7px;
  border: 1px solid var(--line);
  border-radius: 999px;
  font-size: 9.5px;
}

.card-actions {
  display: flex;
  gap: 1px;
}

.meaning {
  margin: 13px 0 0;
  color: var(--text);
  font-size: 13px;
  line-height: 1.65;
}

.zh {
  margin: 4px 0 0;
  color: var(--muted);
  font-size: 11px;
}

.source-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 12px;
  padding-top: 11px;
  border-top: 1px solid rgba(148, 180, 216, 0.08);
}

.source-link {
  color: var(--text-2);
  font-size: 11px;
  transition: color 0.18s ease;
}

.source-link:hover {
  color: var(--accent);
}

.text-btn {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--accent);
  font-size: 10.5px;
}

.source-list {
  margin-top: 9px;
  padding: 10px 12px;
  border: 1px solid rgba(148, 180, 216, 0.1);
  border-radius: 10px;
  background: rgba(7, 13, 23, 0.3);
}

.source-item + .source-item {
  margin-top: 9px;
  padding-top: 9px;
  border-top: 1px solid rgba(148, 180, 216, 0.08);
}

.source-translation {
  margin: 4px 0 0;
  padding-left: 8px;
  border-left: 1px solid rgba(122, 162, 255, 0.35);
  color: var(--text-2);
  font-size: 11px;
  line-height: 1.6;
}

.source-meaning {
  margin: 4px 0 0;
  color: var(--text-2);
  font-size: 11.5px;
  line-height: 1.55;
}

.source-zh {
  margin: 2px 0 0;
  color: var(--muted);
  font-size: 10.5px;
}

.expansion-block {
  margin-top: 10px;
}

.expand-chip {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 4px 9px;
  border: 1px solid rgba(62, 224, 198, 0.22);
  border-radius: 999px;
  background: rgba(62, 224, 198, 0.07);
  color: var(--accent);
  font-size: 10.5px;
  transition: background 0.18s ease, border-color 0.18s ease;
}

.expand-chip:hover,
.expand-chip.is-open {
  background: rgba(62, 224, 198, 0.14);
  border-color: rgba(62, 224, 198, 0.4);
}

.expand-chip svg {
  transition: transform 0.2s ease;
}

.expand-chip.is-open svg {
  transform: rotate(180deg);
}

.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 7px;
  padding: 56px 24px;
  text-align: center;
  color: var(--muted);
}

.empty h3 {
  margin: 4px 0 0;
  color: var(--text);
  font-size: 22px;
}

.empty p {
  margin: 0;
  font-size: 12.5px;
}

.error-box {
  padding: 14px 16px;
  border: 1px solid rgba(255, 122, 138, 0.28);
  border-radius: 12px;
  background: rgba(255, 122, 138, 0.08);
  color: var(--danger);
  font-size: 12.5px;
}

.skeleton-card {
  min-height: 180px;
  gap: 12px;
}

.skeleton-line {
  height: 12px;
  border-radius: 6px;
  background: linear-gradient(
    90deg,
    rgba(148, 180, 216, 0.08),
    rgba(148, 180, 216, 0.16),
    rgba(148, 180, 216, 0.08)
  );
  background-size: 200% 100%;
  animation: shimmer 1.4s ease-in-out infinite;
}

.skeleton-title {
  width: 46%;
  height: 26px;
}

.skeleton-line.short {
  width: 36%;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (max-width: 920px) {
  .vocab-head {
    align-items: flex-start;
    flex-direction: column;
  }

  .vocab-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .vocab-card {
    min-width: 0;
  }
}

@media (max-width: 560px) {
  .toolbar {
    align-items: stretch;
    flex-direction: column;
  }

  .search-wrap {
    max-width: none;
  }

  .filter-tabs {
    justify-content: space-between;
  }

  .filter-btn {
    flex: 1;
    text-align: center;
  }
}
</style>
