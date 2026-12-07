<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import { ArrowLeft, ArrowRight, RefreshCw, Sparkles } from 'lucide-vue-next'
import { api, type AggregatedVocab, type ReviewItem } from '../api'
import AudioButton from '../components/AudioButton.vue'
import RingProgress from '../components/RingProgress.vue'
import { percent } from '../utils'

type Direction = 'meaning-to-term' | 'term-to-meaning'

const queue = ref<ReviewItem[]>([])
const allItems = ref<AggregatedVocab[]>([])
const index = ref(0)
const correctCount = ref(0)
const answered = ref(false)
const selected = ref<string | null>(null)
const options = ref<string[]>([])
const direction = ref<Direction>('meaning-to-term')
// 每一题的作答快照，用于前后翻题时恢复当时的选项与判定
interface StepState {
  answered: boolean
  selected: string | null
  options: string[]
  direction: Direction
}
const stepStates = ref<Array<StepState | null>>([])
const loading = ref(true)
const error = ref<string | null>(null)
const finished = ref(false)
const total = ref(0)

// 复习进度保存在会话里：从「来自哪里」跳到文章/知识点后返回时接着做，不重头开始。
interface ReviewSession {
  queue: ReviewItem[]
  index: number
  correctCount: number
  answered: boolean
  selected: string | null
  options: string[]
  direction: Direction
  finished: boolean
  total: number
  stepStates?: Array<StepState | null>
}
const SESSION_KEY = 'cet6-reader-review-session'

function readSession(): ReviewSession | null {
  try {
    const raw = sessionStorage.getItem(SESSION_KEY)
    if (!raw) return null
    const saved = JSON.parse(raw) as ReviewSession
    if (!Array.isArray(saved.queue) || !saved.queue.length) return null
    if (!Number.isInteger(saved.index) || saved.index < 0 || saved.index >= saved.queue.length) return null
    if (!Array.isArray(saved.options)) return null
    return saved
  } catch {
    return null
  }
}

function saveCurrentStep(): void {
  if (!queue.value.length || stepStates.value.length !== queue.value.length) return
  stepStates.value[index.value] = {
    answered: answered.value,
    selected: selected.value,
    options: [...options.value],
    direction: direction.value,
  }
}

function restoreStep(at: number): void {
  const step = stepStates.value[at]
  if (!step) {
    setupQuestion()
    return
  }
  answered.value = step.answered
  selected.value = step.selected
  options.value = [...step.options]
  direction.value = step.direction
}

function saveSession(): void {
  if (loading.value || !queue.value.length) return
  saveCurrentStep()
  const session: ReviewSession = {
    queue: queue.value,
    index: index.value,
    correctCount: correctCount.value,
    answered: answered.value,
    selected: selected.value,
    options: options.value,
    direction: direction.value,
    finished: finished.value,
    total: total.value,
    stepStates: stepStates.value,
  }
  try {
    sessionStorage.setItem(SESSION_KEY, JSON.stringify(session))
  } catch {
    // 隐私模式下 sessionStorage 可能不可写，忽略即可
  }
}

function clearSession(): void {
  try {
    sessionStorage.removeItem(SESSION_KEY)
  } catch {
    // 同上
  }
}

const current = computed(() => queue.value[index.value] ?? null)
const progress = computed(() =>
  percent(index.value + (answered.value ? 1 : 0), queue.value.length || 1),
)
const correctOption = computed(() => {
  if (!current.value) return ''
  return direction.value === 'meaning-to-term'
    ? current.value.term
    : current.value.meaning_in_context
})
const isCorrect = computed(() => answered.value && selected.value === correctOption.value)
const promptHint = computed(() =>
  direction.value === 'meaning-to-term' ? current.value?.zh_hint ?? '' : '',
)
const sourceRoute = computed(() => {
  const item = current.value
  if (!item) return { name: 'home' }
  if (item.origin === 'translation') {
    return {
      name: 'translation-topic',
      params: { id: item.topic_id || item.article_id },
      query: { ...(item.example_id ? { example: item.example_id } : {}), from: 'review' },
    }
  }
  return {
    name: 'reader',
    params: { id: item.article_id },
    query: { ...(item.sentence_id ? { sentence: item.sentence_id } : {}), from: 'review' },
  }
})
const sourceLabel = computed(() => {
  const item = current.value
  if (!item) return ''
  if (item.origin === 'translation') return `翻译 · ${item.article_title}`
  return item.article_title_zh || item.article_title
})
const sentenceSegments = computed(() => {
  const sentence = current.value?.sentence_text ?? ''
  const term = current.value?.term ?? ''
  if (!sentence || !term) return []
  const at = sentence.toLowerCase().indexOf(term.toLowerCase())
  if (at < 0) return [{ text: sentence, hit: false }]
  return [
    { text: sentence.slice(0, at), hit: false },
    { text: sentence.slice(at, at + term.length), hit: true },
    { text: sentence.slice(at + term.length), hit: false },
  ].filter((part) => part.text.length > 0)
})
const summaryMessage = computed(() => {
  const value = percent(correctCount.value, queue.value.length || 1)
  if (value >= 90) return '这批词已经很稳，明天再来一组。'
  if (value >= 70) return '大部分记住了，错词回词汇本再看一眼。'
  if (value >= 50) return '有进步，重点看没记住的那几个。'
  return '别急，先把错词的扩展卡读一遍。'
})

function shuffle<T>(items: T[]): T[] {
  return [...items].sort(() => Math.random() - 0.5)
}

function setupQuestion(): void {
  const item = current.value
  if (!item) return
  answered.value = false
  selected.value = null
  direction.value = index.value % 2 === 0 ? 'meaning-to-term' : 'term-to-meaning'

  if (direction.value === 'meaning-to-term') {
    const pool = allItems.value
      .filter((entry) => entry.term_key !== item.term_key)
      .map((entry) => entry.term)
    options.value = shuffle([item.term, ...shuffle(pool).slice(0, 3)])
  } else {
    const pool = allItems.value
      .flatMap((entry) => entry.sources.map((source) => source.meaning_in_context))
      .filter((meaning) => meaning !== item.meaning_in_context)
    const unique = [...new Set(pool)]
    options.value = shuffle([item.meaning_in_context, ...shuffle(unique).slice(0, 3)])
  }
}

async function load(forceNew = false): Promise<void> {
  loading.value = true
  error.value = null
  finished.value = false
  index.value = 0
  correctCount.value = 0
  answered.value = false
  selected.value = null
  if (forceNew) clearSession()
  const saved = forceNew ? null : readSession()

  try {
    const [review, vocab] = await Promise.all([api.getReview(15), api.listVocab()])
    allItems.value = vocab.items
    if (saved) {
      queue.value = saved.queue
      stepStates.value =
        Array.isArray(saved.stepStates) && saved.stepStates.length === saved.queue.length
          ? saved.stepStates
          : saved.queue.map(() => null)
      index.value = saved.index
      correctCount.value = saved.correctCount
      const step = stepStates.value[index.value]
      answered.value = step?.answered ?? saved.answered
      selected.value = step?.selected ?? saved.selected
      options.value = step?.options ?? saved.options
      direction.value = step?.direction ?? saved.direction
      finished.value = saved.finished
      total.value = saved.total || review.total
    } else {
      queue.value = review.items
      stepStates.value = queue.value.map(() => null)
      total.value = review.total
      if (queue.value.length === 0) {
        finished.value = true
        return
      }
      setupQuestion()
    }
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    loading.value = false
    saveSession()
  }
}

function choose(option: string): void {
  if (answered.value || !current.value) return
  answered.value = true
  selected.value = option
  const right = option === correctOption.value
  if (right) correctCount.value += 1
  void api
    .postReview({ term_key: current.value.term_key, result: right })
    .catch((cause) => console.error('review log failed', cause))
  saveSession()
}

function next(): void {
  saveCurrentStep()
  if (index.value + 1 >= queue.value.length) {
    finished.value = true
    saveSession()
    return
  }
  index.value += 1
  restoreStep(index.value)
  saveSession()
}

function prev(): void {
  if (index.value <= 0) return
  saveCurrentStep()
  index.value -= 1
  restoreStep(index.value)
  saveSession()
}

function optionClass(option: string): string {
  if (!answered.value) return ''
  if (option === correctOption.value) return 'is-correct'
  if (option === selected.value) return 'is-wrong'
  return 'is-dim'
}

function restart(): void {
  void load(true)
}

onMounted(load)
</script>

<template>
  <div class="review-page">
    <header class="review-head">
      <div>
        <p class="eyebrow">DAILY REVIEW</p>
        <h1 class="display">今日复习</h1>
        <p class="subtitle">从“未掌握 + 收藏”里抽词，做一组轻量卡，只记对错，不做复杂算法。</p>
      </div>
      <button type="button" class="btn btn-sm" :disabled="loading" @click="restart">
        <RefreshCw :size="14" /> 换一组
      </button>
    </header>

    <div v-if="loading" class="review-shell">
      <div class="card quiz-card">
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line"></div>
        <div class="skeleton-line short"></div>
      </div>
    </div>

    <div v-else-if="error" class="review-shell">
      <div class="error-box">{{ error }}</div>
    </div>

    <div v-else-if="queue.length === 0" class="review-shell">
      <div class="card empty-card">
        <Sparkles :size="26" />
        <h2 class="display">今天没有待复习的词</h2>
        <p v-if="total > 0">当前 {{ total }} 个候选词都已标记为掌握。</p>
        <p v-else>先去文章里读几篇，词条会自动进入复习池。</p>
        <RouterLink to="/vocab" class="btn btn-primary">打开词汇本</RouterLink>
      </div>
    </div>

    <div v-else-if="finished" class="review-shell">
      <div class="card summary-card">
        <RingProgress
          :value="percent(correctCount, queue.length)"
          :size="110"
          :stroke="9"
          :label="`${percent(correctCount, queue.length)}%`"
        />
        <div class="summary-copy">
          <p class="eyebrow">SESSION COMPLETE</p>
          <h2 class="display">{{ correctCount }} / {{ queue.length }} 张正确</h2>
          <p class="summary-message">{{ summaryMessage }}</p>
          <div class="summary-actions">
            <button type="button" class="btn" @click="restart">
              <RefreshCw :size="14" /> 再来一组
            </button>
            <RouterLink to="/vocab" class="btn btn-primary">去词汇本</RouterLink>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="review-shell">
      <div class="review-progress">
        <div class="progress-track">
          <div class="progress-fill" :style="{ width: `${progress}%` }"></div>
        </div>
        <span>{{ index + 1 }} / {{ queue.length }}</span>
      </div>

      <div class="card quiz-card">
        <div class="quiz-top">
          <span class="pill pill-accent">
            {{ direction === 'meaning-to-term' ? '英文释义 → 选词' : '单词 → 选释义' }}
          </span>
          <AudioButton v-if="current" :text="current.term" :size="15" />
        </div>

        <div class="prompt-block">
          <p v-if="direction === 'meaning-to-term'" class="prompt-meaning">
            {{ current?.meaning_in_context }}
          </p>
          <h2 v-else class="display prompt-term">{{ current?.term }}</h2>
          <p v-if="promptHint" class="prompt-hint">{{ promptHint }}</p>
          <p class="prompt-question">
            {{ direction === 'meaning-to-term' ? '哪个词最符合这个释义？' : '这个词在这篇文章里是什么意思？' }}
          </p>
        </div>

        <div class="options">
          <button
            v-for="option in options"
            :key="option"
            type="button"
            class="option-btn"
            :class="optionClass(option)"
            :disabled="answered"
            @click="choose(option)"
          >
            {{ option }}
          </button>
        </div>

        <div v-if="answered && current?.sentence_text" class="context-sentence">
          <p class="context-label">原句中的用法</p>
          <p class="context-en">
            <template v-for="(part, partIndex) in sentenceSegments" :key="partIndex">
              <mark v-if="part.hit" class="context-hit">{{ part.text }}</mark>
              <span v-else>{{ part.text }}</span>
            </template>
          </p>
          <p v-if="current.sentence_zh" class="context-zh">{{ current.sentence_zh }}</p>
        </div>

        <div v-if="answered" class="quiz-feedback">
          <p class="verdict" :class="isCorrect ? 'ok' : 'bad'">
            {{ isCorrect ? '正确' : `正确答案：${correctOption}` }}
          </p>
          <RouterLink v-if="current" :to="sourceRoute" class="source-link">
            来自 {{ sourceLabel }}
          </RouterLink>
          <div class="quiz-nav">
            <button type="button" class="btn" :disabled="index === 0" @click="prev">
              <ArrowLeft :size="14" /> 上一个
            </button>
            <button type="button" class="btn btn-primary" @click="next">
              {{ index + 1 >= queue.length ? '看结果' : '下一个' }} <ArrowRight :size="14" />
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.review-page {
  display: flex;
  flex-direction: column;
  gap: 26px;
}

.review-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
}

.review-head h1 {
  margin: 10px 0 6px;
  font-size: clamp(32px, 4vw, 46px);
  line-height: 1.08;
}

.subtitle {
  max-width: 560px;
  margin: 0;
  color: var(--text-2);
  font-size: 13px;
  line-height: 1.7;
}

.review-shell {
  width: min(780px, 100%);
  margin: 0 auto;
}

.review-progress {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
  color: var(--muted);
  font-size: 11px;
}

.progress-track {
  flex: 1;
  height: 5px;
  overflow: hidden;
  border-radius: 999px;
  background: rgba(148, 180, 216, 0.12);
}

.progress-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--accent), var(--accent-2));
  transition: width 0.3s ease;
}

.quiz-card {
  padding: 30px;
}

.quiz-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.prompt-block {
  margin: 26px 0 24px;
}

.prompt-meaning {
  margin: 0;
  color: var(--text);
  font-size: 20px;
  font-weight: 500;
  line-height: 1.6;
}

.prompt-term {
  margin: 0;
  color: var(--accent);
  font-size: clamp(30px, 4vw, 40px);
  line-height: 1.15;
}

.prompt-hint {
  margin: 8px 0 0;
  color: var(--muted);
  font-size: 12px;
}

.prompt-question {
  margin: 16px 0 0;
  color: var(--muted);
  font-size: 11.5px;
  letter-spacing: 0.04em;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.option-btn {
  width: 100%;
  padding: 13px 15px;
  border: 1px solid var(--line-strong);
  border-radius: 12px;
  background: rgba(148, 180, 216, 0.04);
  color: var(--text);
  font-size: 13.5px;
  text-align: left;
  transition: background 0.18s ease, border-color 0.18s ease, transform 0.18s ease, opacity 0.18s ease;
}

.option-btn:hover:not(:disabled) {
  background: rgba(148, 180, 216, 0.1);
  border-color: rgba(148, 180, 216, 0.4);
  transform: translateX(2px);
}

.option-btn.is-correct {
  color: var(--accent);
  border-color: rgba(62, 224, 198, 0.5);
  background: rgba(62, 224, 198, 0.1);
}

.option-btn.is-wrong {
  color: var(--danger);
  border-color: rgba(255, 122, 138, 0.5);
  background: rgba(255, 122, 138, 0.09);
}

.option-btn.is-dim {
  opacity: 0.48;
}

.option-btn:disabled {
  cursor: default;
}

.context-sentence {
  margin-top: 20px;
  padding: 14px 16px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: rgba(148, 180, 216, 0.05);
}

.context-label {
  margin: 0 0 8px;
  color: var(--muted);
  font-size: 10.5px;
  letter-spacing: 0.08em;
}

.context-en {
  margin: 0;
  color: var(--text);
  font-size: 13.5px;
  line-height: 1.7;
}

.context-hit {
  padding: 1px 3px;
  border-radius: 4px;
  background: rgba(62, 224, 198, 0.16);
  color: var(--accent);
}

.context-zh {
  margin: 7px 0 0;
  color: var(--text-2);
  font-size: 12px;
  line-height: 1.6;
}

.quiz-feedback {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
}

.verdict {
  margin: 0;
  font-size: 13px;
  font-weight: 700;
}

.verdict.ok {
  color: var(--accent);
}

.verdict.bad {
  color: var(--danger);
}

.source-link {
  color: var(--muted);
  font-size: 11px;
  transition: color 0.18s ease;
}

.source-link:hover {
  color: var(--accent);
}

.quiz-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-left: auto;
}

.summary-card {
  display: flex;
  align-items: center;
  gap: 30px;
  padding: 34px;
}

.summary-copy h2 {
  margin: 8px 0 7px;
  font-size: clamp(24px, 3vw, 32px);
}

.summary-message {
  margin: 0;
  color: var(--text-2);
  font-size: 13px;
  line-height: 1.7;
}

.summary-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 18px;
}

.empty-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 9px;
  padding: 54px 24px;
  text-align: center;
  color: var(--muted);
}

.empty-card h2 {
  margin: 6px 0 0;
  color: var(--text);
  font-size: 24px;
}

.empty-card p {
  margin: 0;
  font-size: 12.5px;
}

.empty-card .btn {
  margin-top: 8px;
}

.error-box {
  padding: 16px;
  border: 1px solid rgba(255, 122, 138, 0.28);
  border-radius: 12px;
  background: rgba(255, 122, 138, 0.08);
  color: var(--danger);
  font-size: 12.5px;
}

.skeleton-line {
  height: 13px;
  margin-bottom: 12px;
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
  width: 50%;
  height: 32px;
}

.skeleton-line.short {
  width: 34%;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (max-width: 760px) {
  .review-head {
    align-items: flex-start;
    flex-direction: column;
  }

  .quiz-card {
    padding: 22px;
  }

  .summary-card {
    flex-direction: column;
    align-items: flex-start;
  }

  .quiz-nav {
    margin-left: 0;
  }
}
</style>
