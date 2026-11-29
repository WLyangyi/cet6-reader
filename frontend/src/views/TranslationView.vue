<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, BookOpen, Languages, Layers, RefreshCw } from 'lucide-vue-next'
import { api, type TranslationTopicSummary } from '../api'

const items = ref<TranslationTopicSummary[]>([])
const loading = ref(true)
const error = ref<string | null>(null)
const contentErrors = ref<string[]>([])
const reloading = ref(false)

const totals = computed(() => ({
  topics: items.value.length,
  examples: items.value.reduce((sum, item) => sum + item.exampleCount, 0),
  cards: items.value.reduce((sum, item) => sum + item.wordCardCount, 0),
}))

const groups = computed(() => {
  const map = new Map<string, TranslationTopicSummary[]>()
  for (const item of items.value) {
    if (!map.has(item.category)) map.set(item.category, [])
    map.get(item.category)!.push(item)
  }
  return [...map.entries()].map(([category, topics]) => ({ category, topics }))
})

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    const data = await api.listTranslations()
    items.value = [...data.items].sort((a, b) => a.id.localeCompare(b.id))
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
  <div class="tr-page">
    <header class="tr-head">
      <div>
        <p class="eyebrow">CET-6 · TRANSLATION NOTES</p>
        <h1 class="display">翻译知识点</h1>
        <p class="subtitle">
          按知识点归类汉译英题目：点开译文，点译文里高亮的词看知识卡片。高频词、扩展词、难词都会被收录。
        </p>
      </div>
      <div class="tr-stats">
        <div class="stat-card"><strong>{{ totals.topics }}</strong><span>知识点</span></div>
        <div class="stat-card"><strong>{{ totals.examples }}</strong><span>例题</span></div>
        <div class="stat-card"><strong>{{ totals.cards }}</strong><span>知识卡片</span></div>
      </div>
    </header>

    <div class="tr-toolbar">
      <span class="tr-hint"><Languages :size="14" /> 共 {{ groups.length }} 个分类</span>
      <button type="button" class="btn btn-sm" :disabled="reloading" @click="reload">
        <RefreshCw :size="13" /> {{ reloading ? '重载中' : '重载内容' }}
      </button>
    </div>

    <div v-if="error" class="error-box">{{ error }}</div>
    <div v-if="contentErrors.length" class="error-box">
      <p v-for="(message, index) in contentErrors" :key="index">{{ message }}</p>
    </div>

    <div v-if="loading" class="topic-grid">
      <div v-for="index in 3" :key="index" class="topic-card skeleton-card">
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line"></div>
      </div>
    </div>

    <div v-else-if="!items.length" class="empty-state card">
      <BookOpen :size="26" />
      <h3 class="display">知识点还空着</h3>
      <p>
        把题目图片发我，我会按知识点归类、写出参考译文和逐块拆解，并给句子里值得讲的词做知识卡片，
        落成 <code>content/translations/*.json</code> 后这里就会自动出现。
      </p>
    </div>

    <template v-else>
      <section v-for="group in groups" :key="group.category" class="tr-group">
        <div class="section-head">
          <div>
            <h2><Layers :size="16" /> {{ group.category }}</h2>
            <p>{{ group.topics.length }} 个知识点</p>
          </div>
        </div>

        <div class="topic-grid">
          <RouterLink
            v-for="topic in group.topics"
            :key="topic.id"
            :to="`/translation/${topic.id}`"
            class="topic-card"
          >
            <div class="topic-top">
              <span class="topic-category">{{ topic.category }}</span>
              <ArrowRight :size="15" class="topic-arrow" />
            </div>
            <h3 class="topic-title">{{ topic.title }}</h3>
            <p v-if="topic.pattern" class="topic-pattern">{{ topic.pattern }}</p>
            <p class="topic-rule">{{ topic.rule }}</p>
            <div class="topic-meta">
              <span>{{ topic.exampleCount }} 道例题</span>
              <span>{{ topic.wordCardCount }} 张词卡</span>
              <span v-if="topic.pitfallCount">{{ topic.pitfallCount }} 个易错点</span>
            </div>
          </RouterLink>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.tr-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.tr-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
  flex-wrap: wrap;
}

.tr-head h1 {
  margin: 10px 0 8px;
  font-size: clamp(32px, 4vw, 46px);
  line-height: 1.08;
}

.subtitle {
  max-width: 560px;
  margin: 0;
  color: var(--text-2);
  font-size: 13px;
  line-height: 1.75;
}

.tr-stats {
  display: flex;
  gap: 10px;
}

.stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 82px;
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
  margin-top: 5px;
  color: var(--muted);
  font-size: 10.5px;
}

.tr-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.tr-hint {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  color: var(--muted);
}

.error-box {
  padding: 12px 14px;
  border: 1px solid rgba(255, 122, 138, 0.3);
  border-radius: 10px;
  background: rgba(255, 122, 138, 0.07);
  color: var(--danger);
  font-size: 12px;
  line-height: 1.7;
}

.error-box p {
  margin: 0;
}

.tr-group {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.section-head h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--text);
}

.section-head p {
  margin: 5px 0 0;
  font-size: 11.5px;
  color: var(--muted);
}

.topic-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 12px;
}

.topic-card {
  display: flex;
  flex-direction: column;
  padding: 18px 20px 20px;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: linear-gradient(180deg, rgba(16, 29, 48, 0.62), rgba(10, 18, 31, 0.42));
  color: inherit;
  text-decoration: none;
  transition: border-color 0.18s ease, transform 0.18s ease;
}

.topic-card:hover {
  border-color: rgba(62, 224, 198, 0.42);
  transform: translateY(-2px);
}

.topic-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.topic-category {
  padding: 2px 9px;
  border-radius: 999px;
  background: rgba(62, 224, 198, 0.1);
  color: var(--accent);
  font-size: 10.5px;
}

.topic-arrow {
  color: var(--muted);
}

.topic-title {
  margin: 12px 0 0;
  font-size: 16.5px;
  font-weight: 600;
  line-height: 1.5;
  color: var(--text);
}

.topic-pattern {
  margin: 8px 0 0;
  font-family: var(--font-mono);
  font-size: 11.5px;
  line-height: 1.6;
  color: var(--accent-2);
}

.topic-rule {
  margin: 9px 0 0;
  display: -webkit-box;
  overflow: hidden;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  font-size: 12px;
  line-height: 1.7;
  color: var(--text-2);
}

.topic-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: auto;
  padding-top: 16px;
  font-size: 10.5px;
  color: var(--muted);
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 42px 28px;
  text-align: center;
  color: var(--muted);
}

.empty-state h3 {
  margin: 0;
  color: var(--text);
}

.empty-state p {
  max-width: 500px;
  margin: 0;
  font-size: 12.5px;
  line-height: 1.8;
}

.empty-state code {
  font-family: var(--font-mono);
  font-size: 11.5px;
  color: var(--accent-2);
}

.skeleton-card {
  min-height: 150px;
}

.skeleton-line {
  height: 11px;
  margin-bottom: 10px;
  border-radius: 6px;
  background: rgba(148, 180, 216, 0.12);
}

.skeleton-line.skeleton-title {
  width: 60%;
  height: 16px;
}
</style>
