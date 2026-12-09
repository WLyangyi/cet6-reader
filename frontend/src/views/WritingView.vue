<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, FileText, RefreshCw } from 'lucide-vue-next'
import { api, type EssaySampleSummary } from '../api'

const items = ref<EssaySampleSummary[]>([])
const loading = ref(true)
const error = ref<string | null>(null)
const contentErrors = ref<string[]>([])
const reloading = ref(false)

const totals = computed(() => ({
  samples: items.value.length,
  words: items.value.reduce((sum, item) => sum + item.wordCount, 0),
  sentences: items.value.reduce((sum, item) => sum + item.sentenceCount, 0),
}))

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    const data = await api.listEssaySamples()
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
  <div class="wr-page">
    <header class="wr-head">
      <div>
        <p class="eyebrow">CET-6 · MODEL ESSAYS</p>
        <h1 class="display">范文库</h1>
        <p class="subtitle">
          用六级作文模板写出的真题范文：逐句对照中文译文，标出每句对应模板的哪一块，看占位符怎么填成具体话题。
        </p>
      </div>
      <div class="wr-stats">
        <div class="stat-card"><strong>{{ totals.samples }}</strong><span>篇范文</span></div>
        <div class="stat-card"><strong>{{ totals.sentences }}</strong><span>个句子</span></div>
        <div class="stat-card"><strong>{{ totals.words }}</strong><span>总词数</span></div>
      </div>
    </header>

    <div class="wr-toolbar">
      <span class="wr-hint"><FileText :size="14" /> 题目按套用模板写就，逐句可展开译文与出处</span>
      <button type="button" class="btn btn-sm" :disabled="reloading" @click="reload">
        <RefreshCw :size="13" /> {{ reloading ? '重载中' : '重载内容' }}
      </button>
    </div>

    <div v-if="error" class="error-box">{{ error }}</div>
    <div v-if="contentErrors.length" class="error-box">
      <p v-for="(message, index) in contentErrors" :key="index">{{ message }}</p>
    </div>

    <div v-if="loading" class="wr-grid">
      <div v-for="index in 2" :key="index" class="wr-card skeleton-card">
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line"></div>
      </div>
    </div>

    <div v-else-if="!items.length" class="empty-state card">
      <FileText :size="26" />
      <h3 class="display">范文还空着</h3>
      <p>把作文题目发我，我用模板写一篇并逐句翻译，落成 <code>content/essay-samples/*.json</code> 后就会出现在这里。</p>
    </div>

    <div v-else class="wr-grid">
      <RouterLink
        v-for="sample in items"
        :key="sample.id"
        :to="`/writing/${sample.id}`"
        class="wr-card"
      >
        <div class="wr-card-top">
          <span class="wr-category">{{ sample.category }}</span>
          <ArrowRight :size="15" class="wr-arrow" />
        </div>
        <h3 class="wr-title">{{ sample.title }}</h3>
        <p class="wr-topic">{{ sample.topic }}</p>
        <div class="wr-meta">
          <span>{{ sample.wordCount }} 词</span>
          <span>{{ sample.paragraphCount }} 段</span>
          <span>{{ sample.sentenceCount }} 句</span>
          <span v-if="sample.source">{{ sample.source }}</span>
        </div>
        <div class="wr-options">
          <span v-for="option in sample.optionsUsed" :key="option" class="wr-pill">{{ option }}</span>
        </div>
      </RouterLink>
    </div>
  </div>
</template>

<style scoped>
.wr-page { display: flex; flex-direction: column; gap: 24px; }
.wr-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 28px; flex-wrap: wrap; }
.wr-head h1 { margin: 10px 0 8px; font-size: clamp(32px, 4vw, 46px); line-height: 1.08; }
.subtitle { max-width: 560px; margin: 0; color: var(--text-2); font-size: 13px; line-height: 1.75; }
.wr-stats { display: flex; gap: 10px; }
.stat-card { display: flex; flex-direction: column; align-items: center; justify-content: center; min-width: 82px; padding: 12px 14px; border: 1px solid var(--line); border-radius: 12px; background: rgba(16, 29, 48, 0.55); }
.stat-card strong { font-family: var(--font-display); font-size: 24px; font-weight: 600; line-height: 1; }
.stat-card span { margin-top: 5px; color: var(--muted); font-size: 10.5px; }
.wr-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.wr-hint { display: inline-flex; align-items: center; gap: 7px; font-size: 12px; color: var(--muted); }
.error-box { padding: 12px 14px; border: 1px solid rgba(255, 122, 138, 0.3); border-radius: 10px; background: rgba(255, 122, 138, 0.07); color: var(--danger); font-size: 12px; line-height: 1.7; }
.error-box p { margin: 0; }
.wr-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }
.wr-card { display: flex; flex-direction: column; padding: 20px 22px 22px; border: 1px solid var(--line); border-radius: 16px; background: linear-gradient(180deg, rgba(16, 29, 48, 0.62), rgba(10, 18, 31, 0.42)); color: inherit; text-decoration: none; transition: border-color 0.18s ease, transform 0.18s ease; }
.wr-card:hover { border-color: rgba(62, 224, 198, 0.42); transform: translateY(-2px); }
.wr-card-top { display: flex; align-items: center; justify-content: space-between; }
.wr-category { padding: 2px 9px; border-radius: 999px; background: rgba(62, 224, 198, 0.1); color: var(--accent); font-size: 10.5px; }
.wr-arrow { color: var(--muted); }
.wr-title { margin: 14px 0 0; font-size: 18px; font-weight: 600; line-height: 1.5; color: var(--text); }
.wr-topic { margin: 7px 0 0; font-size: 12px; color: var(--accent-2); }
.wr-meta { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; font-size: 10.5px; color: var(--muted); }
.wr-options { display: flex; flex-wrap: wrap; gap: 6px; margin-top: auto; padding-top: 16px; }
.wr-pill { padding: 2px 9px; border-radius: 999px; background: rgba(148, 180, 216, 0.1); color: var(--text-2); font-size: 10.5px; }
.empty-state { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 42px 28px; text-align: center; color: var(--muted); }
.empty-state h3 { margin: 0; color: var(--text); }
.empty-state p { max-width: 500px; margin: 0; font-size: 12.5px; line-height: 1.8; }
.empty-state code { font-family: var(--font-mono); font-size: 11.5px; color: var(--accent-2); }
.skeleton-card { min-height: 150px; }
.skeleton-line { height: 11px; margin-bottom: 10px; border-radius: 6px; background: rgba(148, 180, 216, 0.12); }
.skeleton-line.skeleton-title { width: 60%; height: 16px; }
</style>
