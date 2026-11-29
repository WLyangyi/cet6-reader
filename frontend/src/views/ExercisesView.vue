<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, RotateCcw } from 'lucide-vue-next'
import { api, type ArticlePayload, type Score } from '../api'
import FillInCard from '../components/FillInCard.vue'
import RingProgress from '../components/RingProgress.vue'
import TrueFalseCard from '../components/TrueFalseCard.vue'
import { normalizeAnswer, percent } from '../utils'

const route = useRoute()
const router = useRouter()

const article = ref<ArticlePayload | null>(null)
const loading = ref(true)
const error = ref<string | null>(null)
const saveError = ref<string | null>(null)
const bestScore = ref<Score | null>(null)

const tfAnswers = reactive<Record<string, boolean | null>>({})
const fillValues = reactive<Record<string, string>>({})
const fillResults = reactive<Record<string, boolean | null>>({})
const activeFillId = ref<string | null>(null)
const wordBankOpen = ref(true)
const submitted = ref(false)
const saving = ref(false)

const articleId = computed(() => String(route.params.id ?? ''))
const readingCheck = computed(() => article.value?.exercises.readingCheck ?? [])
const fillIns = computed(() => article.value?.exercises.vocabularyInContext ?? [])
const wordBank = ref<string[]>([])

function shuffleWords(words: string[]): string[] {
  const result = [...words]
  for (let i = result.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    const swap = result[i]
    result[i] = result[j]
    result[j] = swap
  }
  return result
}

const totalQuestions = computed(() => readingCheck.value.length + fillIns.value.length)

const answeredCount = computed(() => {
  let count = 0
  for (const question of readingCheck.value) if (tfAnswers[question.id] != null) count += 1
  for (const question of fillIns.value) if (fillResults[question.id] != null) count += 1
  return count
})

const correctCount = computed(() => {
  let count = 0
  for (const question of readingCheck.value) if (tfAnswers[question.id] === question.answer) count += 1
  for (const question of fillIns.value) if (fillResults[question.id] === true) count += 1
  return count
})

const allAnswered = computed(
  () => totalQuestions.value > 0 && answeredCount.value === totalQuestions.value,
)
const scorePercent = computed(() => percent(correctCount.value, totalQuestions.value))

const scoreMessage = computed(() => {
  if (scorePercent.value >= 90) return '很稳，这篇的细节和词汇都抓住了。'
  if (scorePercent.value >= 70) return '不错，把错题解析看一遍，再重做一次。'
  if (scorePercent.value >= 50) return '基础还在，重点回看词汇卡和旁注。'
  return '先回精读页把句子和词汇过一遍，再来做一次。'
})

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  saveError.value = null
  submitted.value = false
  try {
    const data = await api.getArticle(articleId.value)
    article.value = data
    bestScore.value = data.score
    wordBank.value = shuffleWords(data.exercises.wordBank ?? [])
    for (const question of data.exercises.readingCheck) tfAnswers[question.id] = null
    for (const question of data.exercises.vocabularyInContext) {
      fillValues[question.id] = ''
      fillResults[question.id] = null
    }
  } catch (cause) {
    article.value = null
    error.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    loading.value = false
  }
}

function answerTf(id: string, value: boolean): void {
  if (tfAnswers[id] != null) return
  tfAnswers[id] = value
}

function checkFill(id: string): void {
  if (fillResults[id] != null) return
  const question = fillIns.value.find((item) => item.id === id)
  if (!question) return
  const value = normalizeAnswer(fillValues[id] ?? '')
  if (!value) return
  fillResults[id] = question.acceptedAnswers.some(
    (answer) => normalizeAnswer(answer) === value,
  )
}

function fillWord(word: string): void {
  let target = activeFillId.value
  if (!target || fillResults[target] != null) {
    const next = fillIns.value.find(
      (question) => fillResults[question.id] == null && !fillValues[question.id].trim(),
    )
    target = next?.id ?? null
  }
  if (!target || fillResults[target] != null) return
  fillValues[target] = word
}

async function submitScore(): Promise<void> {
  if (submitted.value || saving.value || !article.value) return
  saving.value = true
  saveError.value = null
  try {
    const saved = await api.saveScore(article.value.id, {
      correct: correctCount.value,
      total: totalQuestions.value,
    })
    bestScore.value = saved
    submitted.value = true
  } catch (cause) {
    submitted.value = true
    saveError.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    saving.value = false
  }
}

function redo(): void {
  wordBank.value = shuffleWords(article.value?.exercises.wordBank ?? [])
  for (const question of readingCheck.value) tfAnswers[question.id] = null
  for (const question of fillIns.value) {
    fillValues[question.id] = ''
    fillResults[question.id] = null
  }
  submitted.value = false
  saveError.value = null
  activeFillId.value = null
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function locate(sentenceId: string): void {
  void router.push({
    name: 'reader',
    params: { id: articleId.value },
    query: { sentence: sentenceId },
  })
}

watch(allAnswered, (value) => {
  if (value) void submitScore()
})

watch(articleId, (id) => {
  if (id) void load()
})

onMounted(load)
</script>

<template>
  <div v-if="loading" class="state-box">
    <div class="skeleton-line skeleton-title"></div>
    <div class="skeleton-line"></div>
    <div class="skeleton-line short"></div>
  </div>

  <div v-else-if="error" class="state-box error-box">
    <strong>作业加载失败</strong>
    <p>{{ error }}</p>
  </div>

  <div v-else-if="article" class="practice-page">
    <header class="practice-head">
      <div class="title-block">
        <RouterLink :to="`/article/${article.id}/read`" class="back-link">
          <ArrowLeft :size="14" /> 返回精读
        </RouterLink>
        <p class="eyebrow">CET-6 · PRACTICE</p>
        <h1 class="display">{{ article.title }}</h1>
        <p class="title-zh">作业 · {{ totalQuestions }} 题 · 即时反馈</p>

        <div class="meta-row">
          <span class="pill pill-accent">{{ article.difficulty }}</span>
          <span class="pill">{{ readingCheck.length }} 判断</span>
          <span class="pill">{{ fillIns.length }} 填空</span>
          <span v-if="bestScore?.attempts" class="pill pill-warm">
            最好成绩 {{ bestScore.best_correct }}/{{ bestScore.best_total }}
          </span>
        </div>
      </div>

      <div class="head-actions no-print">
        <button type="button" class="btn" @click="redo">
          <RotateCcw :size="14" /> 重做
        </button>
      </div>
    </header>

    <div class="reader-tabs no-print">
      <RouterLink :to="`/article/${article.id}/read`" class="tab">精读</RouterLink>
      <RouterLink :to="`/article/${article.id}/practice`" class="tab is-active">作业</RouterLink>
      <div class="tab-progress">
        <span>{{ answeredCount }}/{{ totalQuestions }} 已答</span>
      </div>
    </div>

    <section class="practice-section">
      <div class="section-head">
        <div>
          <p class="eyebrow">READING CHECK</p>
          <h2 class="display">判断正误</h2>
        </div>
        <p>Write T or F. 每题作答后立即显示解析。</p>
      </div>

      <div class="question-list">
        <TrueFalseCard
          v-for="(question, index) in readingCheck"
          :key="question.id"
          :question="question"
          :index="index + 1"
          :selected="tfAnswers[question.id] ?? null"
          @answer="answerTf(question.id, $event)"
          @locate="locate"
        />
      </div>
    </section>

    <section class="practice-section">
      <div class="section-head">
        <div>
          <p class="eyebrow">VOCABULARY IN CONTEXT</p>
          <h2 class="display">语境填空</h2>
        </div>
        <p>词库 10 选 5，点词填入当前输入框。</p>
      </div>

      <div class="word-bank">
        <button type="button" class="bank-toggle" @click="wordBankOpen = !wordBankOpen">
          词库
          <span>{{ wordBankOpen ? '收起' : '展开' }}</span>
        </button>
        <div v-if="wordBankOpen" class="bank-chips">
          <button
            v-for="word in wordBank"
            :key="word"
            type="button"
            class="bank-chip"
            @click="fillWord(word)"
          >
            {{ word }}
          </button>
        </div>
      </div>

      <div class="question-list">
        <FillInCard
          v-for="(question, index) in fillIns"
          :key="question.id"
          :question="question"
          :index="readingCheck.length + index + 1"
          :value="fillValues[question.id] ?? ''"
          :locked="fillResults[question.id] != null"
          :correct="fillResults[question.id] ?? null"
          @update:value="fillValues[question.id] = $event"
          @check="checkFill(question.id)"
          @focus="activeFillId = question.id"
          @locate="locate"
        />
      </div>
    </section>

    <section v-if="submitted" class="score-panel">
      <RingProgress
        :value="scorePercent"
        :size="96"
        :stroke="8"
        :label="`${scorePercent}%`"
      />

      <div class="score-copy">
        <p class="eyebrow">SESSION COMPLETE</p>
        <h2 class="display">{{ correctCount }} / {{ totalQuestions }} 题正确</h2>
        <p class="score-message">{{ scoreMessage }}</p>
        <p v-if="bestScore?.attempts" class="best-line">
          历史最好 {{ bestScore.best_correct }}/{{ bestScore.best_total }} · 已做
          {{ bestScore.attempts }} 次
        </p>
        <p v-if="saveError" class="save-warning">成绩保存失败：{{ saveError }}</p>

        <div class="score-actions no-print">
          <button type="button" class="btn" @click="redo">
            <RotateCcw :size="14" /> 再做一次
          </button>
          <RouterLink :to="`/article/${article.id}/read`" class="btn btn-primary">
            返回精读
          </RouterLink>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.practice-page {
  display: flex;
  flex-direction: column;
}

.practice-head {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 28px;
  align-items: end;
  padding-top: 6px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-bottom: 18px;
  color: var(--muted);
  font-size: 12px;
  transition: color 0.18s ease;
}

.back-link:hover {
  color: var(--accent);
}

.title-block h1 {
  margin: 12px 0 7px;
  font-size: clamp(30px, 4.2vw, 48px);
  line-height: 1.08;
}

.title-zh {
  margin: 0;
  color: var(--text-2);
  font-size: 14px;
}

.meta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 14px;
}

.head-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 8px;
  padding-bottom: 4px;
}

.reader-tabs {
  display: flex;
  align-items: center;
  gap: 4px;
  width: fit-content;
  margin: 30px 0;
  padding: 5px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: rgba(16, 29, 48, 0.55);
  backdrop-filter: blur(14px);
}

.tab {
  padding: 8px 18px;
  border-radius: 999px;
  color: var(--text-2);
  font-size: 12.5px;
  transition: color 0.18s ease, background 0.18s ease;
}

.tab:hover {
  color: var(--text);
}

.tab.is-active {
  color: #041018;
  background: linear-gradient(135deg, rgba(62, 224, 198, 0.95), rgba(122, 162, 255, 0.9));
  font-weight: 650;
}

.tab-progress {
  margin-left: 10px;
  padding-right: 12px;
  color: var(--muted);
  font-size: 11px;
}

.practice-section {
  margin-top: 38px;
}

.question-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.word-bank {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
  padding: 13px 16px;
  border: 1px solid rgba(122, 162, 255, 0.16);
  border-radius: 14px;
  background: rgba(122, 162, 255, 0.05);
}

.bank-toggle {
  display: flex;
  align-items: center;
  gap: 8px;
  align-self: flex-start;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--text-2);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.bank-toggle span {
  color: var(--muted);
  font-weight: 500;
  letter-spacing: 0;
  text-transform: none;
}

.bank-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.bank-chip {
  padding: 6px 11px;
  border: 1px solid rgba(122, 162, 255, 0.24);
  border-radius: 999px;
  background: rgba(122, 162, 255, 0.08);
  color: var(--text);
  font-family: var(--font-mono);
  font-size: 11.5px;
  transition: background 0.18s ease, border-color 0.18s ease, transform 0.18s ease;
}

.bank-chip:hover {
  background: rgba(122, 162, 255, 0.16);
  border-color: rgba(122, 162, 255, 0.42);
  transform: translateY(-1px);
}

.score-panel {
  display: flex;
  align-items: center;
  gap: 26px;
  margin-top: 44px;
  padding: 26px;
  border: 1px solid rgba(62, 224, 198, 0.26);
  border-radius: var(--radius);
  background: linear-gradient(135deg, rgba(62, 224, 198, 0.09), rgba(122, 162, 255, 0.05));
  box-shadow: 0 24px 70px rgba(0, 0, 0, 0.35);
}

.score-copy h2 {
  margin: 8px 0 6px;
  font-size: clamp(24px, 3vw, 32px);
}

.score-message {
  margin: 0;
  color: var(--text-2);
  font-size: 13px;
  line-height: 1.7;
}

.best-line {
  margin: 7px 0 0;
  color: var(--muted);
  font-size: 11.5px;
}

.save-warning {
  margin: 7px 0 0;
  color: var(--danger);
  font-size: 11.5px;
}

.score-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
}

.state-box {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 40px 0;
}

.error-box {
  padding: 18px;
  border: 1px solid rgba(255, 122, 138, 0.28);
  border-radius: 14px;
  background: rgba(255, 122, 138, 0.08);
  color: var(--danger);
}

.error-box p {
  margin: 6px 0 0;
  color: var(--text-2);
  font-size: 12.5px;
}

.skeleton-line {
  height: 13px;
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
  width: 52%;
  height: 38px;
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

@media (max-width: 900px) {
  .practice-head {
    grid-template-columns: 1fr;
    align-items: start;
  }

  .head-actions {
    justify-content: flex-start;
  }

  .score-panel {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 620px) {
  .reader-tabs {
    width: 100%;
  }

  .tab {
    flex: 1;
    text-align: center;
  }

  .tab-progress {
    display: none;
  }
}
</style>
