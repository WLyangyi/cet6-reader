<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, BookOpen, PenLine, RefreshCw } from 'lucide-vue-next'
import { api, type EssaySummary } from '../api'

const items = ref<EssaySummary[]>([])
const loading = ref(true)
const error = ref<string | null>(null)
const contentErrors = ref<string[]>([])
const reloading = ref(false)

const totals = computed(() => ({
  essays: items.value.length,
  sections: items.value.reduce((sum, item) => sum + item.sectionCount, 0),
  options: items.value.reduce((sum, item) => sum + item.optionCount, 0),
}))

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    const data = await api.listEssays()
    items.value = data.items
    contentErrors.value = data.errors
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    loading.value = false
  }
}

async function reload(): Promise<void> {
  reloading.value = true
  try {
    await api.reloadArticles()
    await load()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    reloading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="es-page">
    <header class="es-head">
      <div>
        <p class="eyebrow">CET-6 · WRITING TEMPLATE</p>
        <h1 class="display">作文模板</h1>
        <p class="subtitle">
          三段式模板逐句升级：看升级后的成句、每一处换了什么词和句式，再用占位符填法示例套到自己的题目上。
        </p>
      </div>
      <div class="es-stats">
        <div class="stat-card"><strong>{{ totals.essays }}</strong><span>套模板</span></div>
        <div class="stat-card"><strong>{{ totals.sections }}</strong><span>个段落</span></div>
        <div class="stat-card"><strong>{{ totals.options }}</strong><span>条论据</span></div>
      </div>
    </header>

    <div class="es-toolbar">
      <span class="es-hint"><PenLine :size="14" /> 原意不变，只升级语言</span>
      <button type="button" class="btn btn-sm" :disabled="reloading" @click="reload">
        <RefreshCw :size="13" /> {{ reloading ? '重载中' : '重载内容' }}
      </button>
    </div>

    <div v-if="error" class="error-box">{{ error }}</div>
    <div v-if="contentErrors.length" class="error-box">
      <p v-for="(message, index) in contentErrors" :key="index">{{ message }}</p>
    </div>

    <div v-if="loading" class="es-grid">
      <div v-for="index in 2" :key="index" class="es-card skeleton-card">
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line"></div>
      </div>
    </div>

    <div v-else-if="!items.length" class="empty-state card">
      <BookOpen :size="26" />
      <h3 class="display">模板还空着</h3>
      <p>把课件截图发来，我整理成 <code>content/essays/*.json</code> 后这里会自动出现。</p>
    </div>

    <div v-else class="es-grid">
      <RouterLink
        v-for="essay in items"
        :key="essay.id"
        :to="`/essay/${essay.id}`"
        class="es-card"
      >
        <div class="es-card-top">
          <span class="es-category">{{ essay.category }}</span>
          <ArrowRight :size="15" class="es-arrow" />
        </div>
        <h3 class="es-title">{{ essay.title }}</h3>
        <p class="es-pattern">{{ essay.pattern }}</p>
        <p class="es-summary">{{ essay.summary }}</p>
        <div class="es-meta">
          <span>{{ essay.sectionCount }} 段</span>
          <span>{{ essay.optionCount }} 条论据</span>
          <span>{{ essay.placeholderCount }} 个槽位</span>
          <span v-if="essay.wordRange">{{ essay.wordRange }}</span>
        </div>
      </RouterLink>
    </div>
  </div>
</template>

<style scoped>
.es-page { display: flex; flex-direction: column; gap: 24px; }
.es-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 28px; flex-wrap: wrap; }
.es-head h1 { margin: 10px 0 8px; font-size: clamp(32px, 4vw, 46px); line-height: 1.08; }
.subtitle { max-width: 560px; margin: 0; color: var(--text-2); font-size: 13px; line-height: 1.75; }
.es-stats { display: flex; gap: 10px; }
.stat-card { display: flex; flex-direction: column; align-items: center; justify-content: center; min-width: 82px; padding: 12px 14px; border: 1px solid var(--line); border-radius: 12px; background: rgba(16, 29, 48, 0.55); }
.stat-card strong { font-family: var(--font-display); font-size: 24px; font-weight: 600; line-height: 1; }
.stat-card span { margin-top: 5px; color: var(--muted); font-size: 10.5px; }
.es-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.es-hint { display: inline-flex; align-items: center; gap: 7px; font-size: 12px; color: var(--muted); }
.error-box { padding: 12px 14px; border: 1px solid rgba(255, 122, 138, 0.3); border-radius: 10px; background: rgba(255, 122, 138, 0.07); color: var(--danger); font-size: 12px; line-height: 1.7; }
.error-box p { margin: 0; }
.es-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }
.es-card { display: flex; flex-direction: column; padding: 20px 22px 22px; border: 1px solid var(--line); border-radius: 16px; background: linear-gradient(180deg, rgba(16, 29, 48, 0.62), rgba(10, 18, 31, 0.42)); color: inherit; text-decoration: none; transition: border-color 0.18s ease, transform 0.18s ease; }
.es-card:hover { border-color: rgba(62, 224, 198, 0.42); transform: translateY(-2px); }
.es-card-top { display: flex; align-items: center; justify-content: space-between; }
.es-category { padding: 2px 9px; border-radius: 999px; background: rgba(62, 224, 198, 0.1); color: var(--accent); font-size: 10.5px; }
.es-arrow { color: var(--muted); }
.es-title { margin: 14px 0 0; font-size: 18px; font-weight: 600; line-height: 1.5; color: var(--text); }
.es-pattern { margin: 9px 0 0; font-family: var(--font-mono); font-size: 11.5px; line-height: 1.6; color: var(--accent-2); }
.es-summary { margin: 10px 0 0; font-size: 12px; line-height: 1.75; color: var(--text-2); display: -webkit-box; overflow: hidden; -webkit-box-orient: vertical; -webkit-line-clamp: 3; }
.es-meta { display: flex; flex-wrap: wrap; gap: 10px; margin-top: auto; padding-top: 16px; font-size: 10.5px; color: var(--muted); }
.empty-state { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 42px 28px; text-align: center; color: var(--muted); }
.empty-state h3 { margin: 0; color: var(--text); }
.empty-state p { max-width: 500px; margin: 0; font-size: 12.5px; line-height: 1.8; }
.empty-state code { font-family: var(--font-mono); font-size: 11.5px; color: var(--accent-2); }
.skeleton-card { min-height: 150px; }
.skeleton-line { height: 11px; margin-bottom: 10px; border-radius: 6px; background: rgba(148, 180, 216, 0.12); }
.skeleton-line.skeleton-title { width: 60%; height: 16px; }
</style>
