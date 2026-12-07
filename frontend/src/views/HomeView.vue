<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, BookOpen, PenLine, RefreshCw, Sparkles } from 'lucide-vue-next'
import { api, type ArticleSummary } from '../api'
import RingProgress from '../components/RingProgress.vue'
import { percent } from '../utils'

const articles = ref<ArticleSummary[]>([])
const loading = ref(true)
const error = ref<string | null>(null)
const contentErrors = ref<string[]>([])
const reloading = ref(false)

const totals = computed(() => ({
  articles: articles.value.length,
  vocab: articles.value.reduce((sum, article) => sum + article.vocabularyCount, 0),
  sentences: articles.value.reduce((sum, article) => sum + article.sentenceCount, 0),
}))

const continueArticle = computed(() => {
  const withProgress = articles.value
    .filter((article) => article.progress.updated_at)
    .sort((a, b) => (b.progress.updated_at ?? '').localeCompare(a.progress.updated_at ?? ''))
  return withProgress[0] ?? articles.value[0] ?? null
})

const heroProgress = computed(() =>
  continueArticle.value
    ? percent(continueArticle.value.progress.viewed_count, continueArticle.value.sentenceCount)
    : 0,
)

function progressOf(article: ArticleSummary): number {
  return percent(article.progress.viewed_count, article.sentenceCount)
}

function scoreLabel(article: ArticleSummary): string {
  if (!article.score.attempts) return '作业未开始'
  return `最好成绩 ${article.score.best_correct}/${article.score.best_total}`
}

function serialLabel(serial: number): string {
  return `#${String(serial || 0).padStart(2, '0')}`
}

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    const data = await api.listArticles()
    articles.value = [...data.items].sort((a, b) => b.serial - a.serial)
    contentErrors.value = data.errors
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    loading.value = false
  }
}

async function reloadArticles(): Promise<void> {
  reloading.value = true
  try {
    const data = await api.reloadArticles()
    contentErrors.value = data.errors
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
  <div class="home">
    <section class="hero">
      <div class="hero-copy">
        <p class="eyebrow">CET-6 · INTENSIVE READING</p>
        <h1 class="display">
          把每篇文章，<br />
          <span class="grad">读成你的词汇库。</span>
        </h1>
        <p class="hero-sub">
          逐句翻译、语境词汇、成组扩展、旁注笔记，再加一份即时反馈的作业。
        </p>

        <div class="hero-actions">
          <RouterLink
            v-if="continueArticle"
            :to="`/article/${continueArticle.id}/read`"
            class="btn btn-primary"
          >
            继续学习 <ArrowRight :size="15" />
          </RouterLink>
          <RouterLink to="/essay" class="btn">
            <PenLine :size="15" /> 作文模板
          </RouterLink>
          <RouterLink to="/vocab" class="btn">
            <BookOpen :size="15" /> 打开词汇本
          </RouterLink>
        </div>

        <div class="hero-stats">
          <div>
            <strong>{{ totals.articles }}</strong>
            <span>篇文章</span>
          </div>
          <div>
            <strong>{{ totals.vocab }}</strong>
            <span>个词条</span>
          </div>
          <div>
            <strong>{{ totals.sentences }}</strong>
            <span>个句子</span>
          </div>
        </div>
      </div>

      <div class="hero-visual" aria-hidden="true">
        <div class="hero-glow"></div>
        <div class="float-card float-1">
          <span class="float-term">circadian rhythm</span>
          <span class="float-zh">昼夜节律</span>
        </div>
        <div class="float-card float-2">
          <span class="float-term">adapt / adopt</span>
          <span class="float-zh">易混辨析</span>
        </div>
        <div class="float-card float-3">
          <span class="float-term">release</span>
          <span class="float-zh">释放 · 搭配</span>
        </div>
        <div class="hero-ring">
          <RingProgress :value="heroProgress" :size="132" :stroke="7" :label="`${heroProgress}%`" />
        </div>
      </div>
    </section>

    <section class="library">
      <div class="section-head">
        <div>
          <p class="eyebrow">LIBRARY</p>
          <h2 class="display">文章库</h2>
        </div>
        <button class="btn btn-sm" type="button" :disabled="reloading" @click="reloadArticles">
          <RefreshCw :size="14" :class="{ spin: reloading }" />
          {{ reloading ? '刷新中' : '刷新文章' }}
        </button>
      </div>

      <div v-if="contentErrors.length" class="warning">
        <Sparkles :size="15" />
        <div>
          <strong>有文章没有加载成功</strong>
          <p v-for="item in contentErrors" :key="item">{{ item }}</p>
        </div>
      </div>

      <div v-if="error" class="error-box">
        {{ error }}
      </div>

      <div v-if="loading" class="article-grid">
        <div v-for="index in 2" :key="index" class="article-card card skeleton-card">
          <div class="skeleton-line skeleton-title"></div>
          <div class="skeleton-line"></div>
          <div class="skeleton-line short"></div>
        </div>
      </div>

      <div v-else-if="articles.length === 0" class="empty card">
        <BookOpen :size="26" />
        <h3 class="display">还没有文章</h3>
        <p>把文章截图发到对话里，我生成内容后刷新即可出现在这里。</p>
      </div>

      <div v-else class="article-grid">
        <RouterLink
          v-for="article in articles"
          :key="article.id"
          :to="`/article/${article.id}/read`"
          class="article-card card"
        >
          <div class="article-card__top">
            <div class="article-card__title">
              <div class="article-card__badges">
                <span class="serial-badge">{{ serialLabel(article.serial) }}</span>
                <span class="pill pill-accent">{{ article.difficulty }}</span>
              </div>
              <h3 class="display">{{ article.title }}</h3>
              <p class="article-zh">{{ article.titleZh }}</p>
            </div>
            <RingProgress
              :value="progressOf(article)"
              :size="58"
              :stroke="5"
              :label="`${progressOf(article)}%`"
            />
          </div>

          <div class="article-meta">
            <span>{{ article.wordCount }} words</span>
            <span>{{ article.vocabularyCount }} 词条</span>
            <span>{{ article.annotationCount }} 条笔记</span>
          </div>

          <div class="tag-row">
            <span v-for="tag in article.tags" :key="tag" class="pill">{{ tag }}</span>
          </div>

          <footer class="article-card__foot">
            <span class="score">{{ scoreLabel(article) }}</span>
            <span class="go">进入精读 <ArrowRight :size="14" /></span>
          </footer>
        </RouterLink>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home {
  display: flex;
  flex-direction: column;
  gap: 64px;
}

.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(320px, 0.92fr);
  gap: 40px;
  align-items: center;
  padding-top: 28px;
}

.hero-copy h1 {
  margin: 14px 0 16px;
  font-size: clamp(36px, 5vw, 62px);
  line-height: 1.06;
}

.grad {
  background: linear-gradient(100deg, var(--accent) 10%, var(--accent-2) 70%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.hero-sub {
  max-width: 520px;
  margin: 0;
  color: var(--text-2);
  font-size: 15px;
  line-height: 1.8;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 26px;
}

.hero-stats {
  display: flex;
  gap: 34px;
  margin-top: 42px;
  padding-top: 22px;
  border-top: 1px solid var(--line);
}

.hero-stats div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.hero-stats strong {
  font-family: var(--font-display);
  font-size: 26px;
  font-weight: 600;
  line-height: 1;
}

.hero-stats span {
  color: var(--muted);
  font-size: 11px;
  letter-spacing: 0.08em;
}

.hero-visual {
  position: relative;
  min-height: 390px;
}

.hero-glow {
  position: absolute;
  inset: 12% 6%;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(62, 224, 198, 0.18), transparent 62%);
  filter: blur(6px);
}

.float-card {
  position: absolute;
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 12px 15px;
  border: 1px solid var(--line);
  border-radius: 13px;
  background: linear-gradient(180deg, rgba(22, 38, 60, 0.86), rgba(12, 21, 36, 0.9));
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(16px);
  animation: float 7s ease-in-out infinite;
}

.float-term {
  color: var(--text);
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 600;
}

.float-zh {
  color: var(--muted);
  font-size: 10.5px;
}

.float-1 {
  top: 24px;
  left: 0;
  transform: rotate(-3deg);
}

.float-2 {
  top: 118px;
  right: 0;
  animation-delay: -2.4s;
  transform: rotate(2.5deg);
}

.float-3 {
  bottom: 36px;
  left: 22px;
  animation-delay: -4.1s;
  transform: rotate(1.5deg);
}

.hero-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

@keyframes float {
  0%,
  100% {
    translate: 0 0;
  }
  50% {
    translate: 0 -10px;
  }
}

.library {
  display: flex;
  flex-direction: column;
}

.article-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.article-card {
  display: flex;
  flex-direction: column;
  padding: 22px;
  transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
}

.article-card:hover {
  transform: translateY(-3px);
  border-color: rgba(62, 224, 198, 0.3);
  box-shadow: 0 24px 70px rgba(0, 0, 0, 0.5), 0 0 0 1px rgba(62, 224, 198, 0.08);
}

.article-card__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
}

.article-card__title {
  min-width: 0;
}

.article-card__badges {
  display: flex;
  align-items: center;
  gap: 8px;
}

.serial-badge {
  padding: 2px 7px;
  border: 1px solid rgba(62, 224, 198, 0.3);
  border-radius: 6px;
  background: rgba(62, 224, 198, 0.08);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.06em;
  line-height: 1.4;
}

.article-card__title h3 {
  margin: 10px 0 5px;
  font-size: 22px;
  line-height: 1.22;
}

.article-zh {
  margin: 0;
  color: var(--text-2);
  font-size: 12.5px;
}

.article-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 16px;
  color: var(--muted);
  font-size: 11.5px;
}

.article-meta span {
  position: relative;
}

.article-meta span + span::before {
  content: "·";
  margin-right: 14px;
  color: rgba(148, 180, 216, 0.4);
}

.tag-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 14px;
}

.article-card__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: auto;
  padding-top: 18px;
}

.score {
  color: var(--muted);
  font-size: 11.5px;
}

.go {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--accent);
  font-size: 12.5px;
  font-weight: 600;
}

.warning,
.error-box {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  margin-bottom: 16px;
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px solid rgba(246, 180, 92, 0.24);
  background: rgba(246, 180, 92, 0.07);
  color: var(--warm);
  font-size: 12.5px;
}

.warning strong {
  display: block;
  margin-bottom: 3px;
}

.warning p {
  margin: 2px 0 0;
  color: var(--text-2);
}

.error-box {
  border-color: rgba(255, 122, 138, 0.28);
  background: rgba(255, 122, 138, 0.08);
  color: var(--danger);
}

.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 60px 24px;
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

.skeleton-card {
  min-height: 210px;
  gap: 14px;
}

.skeleton-line {
  height: 12px;
  border-radius: 6px;
  background: linear-gradient(90deg, rgba(148, 180, 216, 0.08), rgba(148, 180, 216, 0.16), rgba(148, 180, 216, 0.08));
  background-size: 200% 100%;
  animation: shimmer 1.4s ease-in-out infinite;
}

.skeleton-title {
  width: 60%;
  height: 26px;
}

.skeleton-line.short {
  width: 40%;
}

.spin {
  animation: spin 0.9s linear infinite;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 960px) {
  .hero {
    grid-template-columns: 1fr;
  }

  .hero-visual {
    min-height: 300px;
  }

  .article-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .home {
    gap: 46px;
  }

  .hero-stats {
    gap: 22px;
  }

  .hero-visual {
    min-height: 250px;
  }

  .float-card {
    padding: 9px 11px;
  }

  .float-term {
    font-size: 12.5px;
  }
}
</style>
