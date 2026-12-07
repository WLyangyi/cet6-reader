<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, Languages, NotebookPen, PenLine, X } from 'lucide-vue-next'
import ArticleText from '../components/ArticleText.vue'
import HoverSummary from '../components/HoverSummary.vue'
import NoteCard from '../components/NoteCard.vue'
import NotesLane from '../components/NotesLane.vue'
import ReadingQuestions from '../components/ReadingQuestions.vue'
import RingProgress from '../components/RingProgress.vue'
import VocabTable from '../components/VocabTable.vue'
import WordNoteCard from '../components/WordNoteCard.vue'
import { useMarginNotes } from '../composables/useMarginNotes'
import { useReaderStore } from '../stores/reader'
import { termKey } from '../utils'

const route = useRoute()
const reader = useReaderStore()

const articleText = ref<InstanceType<typeof ArticleText> | null>(null)
const articleRef = ref<HTMLElement | null>(null)
const laneRef = ref<HTMLElement | null>(null)

const articleId = computed(() => String(route.params.id ?? ''))
const article = computed(() => reader.article)

const activeWordEntry = computed(() => {
  const key = reader.activeWordKey
  if (!key) return null
  return article.value?.vocabulary.find((entry) => termKey(entry.term) === key) ?? null
})

const sentenceIndexById = computed(() => {
  const map: Record<string, number> = {}
  reader.sentences.forEach((sentence, index) => {
    map[sentence.id] = index + 1
  })
  return map
})

const notePanelSentenceId = ref<string | null>(null)

const activeSentenceAnnotations = computed(() => {
  if (!notePanelSentenceId.value) return []
  return reader.annotationsBySentence[notePanelSentenceId.value] ?? []
})

const notePanelSentenceIndex = computed(() => {
  if (!notePanelSentenceId.value) return null
  return sentenceIndexById.value[notePanelSentenceId.value] ?? null
})

const annotationCounts = computed(() => {
  const counts: Record<string, number> = {}
  for (const annotation of article.value?.annotations ?? []) {
    counts[annotation.sentenceId] = (counts[annotation.sentenceId] ?? 0) + 1
  }
  return counts
})

const hoveredSentenceId = ref<string | null>(null)
const hoveredWordKey = ref<string | null>(null)

const hoveredSentence = computed(() =>
  hoveredSentenceId.value
    ? reader.sentenceById.get(hoveredSentenceId.value) ?? null
    : null,
)

const hoveredAnnotations = computed(() =>
  hoveredSentenceId.value
    ? reader.annotationsBySentence[hoveredSentenceId.value] ?? []
    : [],
)

const hoveredWord = computed(() =>
  hoveredWordKey.value
    ? reader.article?.vocabulary.find(
        (entry) => termKey(entry.term) === hoveredWordKey.value,
      ) ?? null
    : null,
)

const hoveredSentenceIndex = computed(() => {
  if (!hoveredSentenceId.value) return null
  const index = reader.sentences.findIndex(
    (sentence) => sentence.id === hoveredSentenceId.value,
  )
  return index >= 0 ? index + 1 : null
})

const layoutKey = computed(() =>
  [
    article.value?.id ?? '',
    reader.activeSentenceId ?? '',
    [...reader.revealed].sort().join(','),
    reader.activeWordKey ?? '',
    reader.activeWordSentenceId ?? '',
    [...reader.pinnedWords].sort().join(','),
    reader.showAllTranslations ? '1' : '0',
    reader.showAllNotes ? '1' : '0',
  ].join('|'),
)

function getSentenceElement(sentenceId: string): HTMLElement | null {
  return articleText.value?.getSentenceElement(sentenceId) ?? null
}

const { schedule } = useMarginNotes({
  laneRef,
  articleRef,
  getSentenceElement,
  layoutKey,
})

async function loadArticle(id: string): Promise<void> {
  if (!id) return
  await reader.load(id)
  await nextTick()
  schedule()
}

onMounted(async () => {
  await loadArticle(articleId.value)
  const target = route.query.sentence
  if (typeof target === 'string' && target) {
    reader.revealSentence(target)
    await nextTick()
    schedule()
    getSentenceElement(target)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }
})

watch(articleId, (id) => {
  notePanelSentenceId.value = null
  if (id) void loadArticle(id)
})

function selectSentence(sentenceId: string): void {
  const wasActive =
    reader.activeSentenceId === sentenceId && reader.revealed.has(sentenceId)
  reader.activateSentence(sentenceId)
  nextTick(schedule)
  const hasAnnotations = (reader.annotationsBySentence[sentenceId]?.length ?? 0) > 0
  notePanelSentenceId.value = !wasActive && hasAnnotations ? sentenceId : null
}

function locateSentence(sentenceId: string): void {
  reader.activateSentence(sentenceId, { reveal: true, toggle: false })
  notePanelSentenceId.value =
    (reader.annotationsBySentence[sentenceId]?.length ?? 0) > 0 ? sentenceId : null
  nextTick(() => {
    schedule()
    getSentenceElement(sentenceId)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  })
}

function selectWord(key: string, sentenceId: string): void {
  notePanelSentenceId.value = null
  reader.activateWord(key, sentenceId)
  nextTick(schedule)
}

function selectWordFromTable(key: string, sentenceId: string): void {
  notePanelSentenceId.value = null
  reader.activateWord(key, sentenceId)
  nextTick(() => {
    schedule()
    getSentenceElement(sentenceId)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  })
}

function closeNotePanel(): void {
  notePanelSentenceId.value = null
  nextTick(schedule)
}

function onHoverSentence(sentenceId: string | null): void {
  hoveredSentenceId.value = sentenceId
  if (!sentenceId) hoveredWordKey.value = null
}

function onHoverWord(key: string | null, sentenceId: string | null): void {
  hoveredWordKey.value = key
  if (sentenceId) hoveredSentenceId.value = sentenceId
}

function focusHovered(): void {
  if (hoveredWordKey.value && hoveredSentenceId.value) {
    selectWord(hoveredWordKey.value, hoveredSentenceId.value)
    return
  }
  if (hoveredSentenceId.value) {
    reader.activateSentence(hoveredSentenceId.value, { reveal: true, toggle: false })
    notePanelSentenceId.value =
      (reader.annotationsBySentence[hoveredSentenceId.value]?.length ?? 0) > 0
        ? hoveredSentenceId.value
        : null
    nextTick(schedule)
  }
}

function closeTranslation(sentenceId: string): void {
  reader.hideSentence(sentenceId)
  nextTick(schedule)
}

function closeWord(key: string): void {
  reader.closeWord(key)
  nextTick(schedule)
}

function togglePin(key: string): void {
  reader.togglePin(key)
  nextTick(schedule)
}

function toggleStar(key: string): void {
  void reader.setStarred(key, !reader.stateFor(key).starred)
}

function toggleMastered(key: string): void {
  void reader.setMastered(key, !reader.stateFor(key).mastered)
}
</script>

<template>
  <div v-if="reader.loading" class="reader-state">
    <div class="skeleton-reader">
      <div class="skeleton-line skeleton-title"></div>
      <div class="skeleton-line"></div>
      <div class="skeleton-line"></div>
      <div class="skeleton-line short"></div>
    </div>
  </div>

  <div v-else-if="reader.error" class="reader-state error-box">
    <strong>文章加载失败</strong>
    <p>{{ reader.error }}</p>
  </div>

  <div v-else-if="article" class="reader-page">
    <header class="reader-head">
      <div class="title-block">
        <RouterLink v-if="route.query.from === 'review'" to="/review" class="back-link review-back">
          <ArrowLeft :size="14" /> 返回今日复习
        </RouterLink>
        <RouterLink to="/" class="back-link">
          <ArrowLeft :size="14" /> 文章库
        </RouterLink>
        <p class="eyebrow">CET-6 · INTENSIVE READING</p>
        <h1 class="display">{{ article.title }}</h1>
        <p class="title-zh">{{ article.titleZh }}</p>

        <div class="meta-row">
          <span class="pill pill-accent">{{ article.difficulty }}</span>
          <span class="pill">{{ article.wordCount }} words</span>
          <span class="pill">{{ article.vocabulary.length }} 词条</span>
          <span class="pill">{{ article.annotations.length }} 条笔记</span>
          <span v-if="article.readingQuestions?.length" class="pill">
            {{ article.readingQuestions.length }} 道阅读题
          </span>
          <span v-if="reader.score?.attempts" class="pill pill-warm">
            最好成绩 {{ reader.score.best_correct }}/{{ reader.score.best_total }}
          </span>
        </div>
      </div>

      <div class="head-actions no-print">
        <button
          type="button"
          class="btn"
          :class="{ 'is-on': reader.showAllTranslations }"
          @click="reader.toggleAllTranslations()"
        >
          <Languages :size="15" />
          {{ reader.showAllTranslations ? '隐藏译文' : '显示全文翻译' }}
        </button>
        <button
          type="button"
          class="btn"
          :class="{ 'is-on': reader.showAllNotes }"
          @click="reader.toggleAllNotes()"
        >
          <NotebookPen :size="15" />
          {{ reader.showAllNotes ? '收起笔记' : '显示全部笔记' }}
        </button>
        <RouterLink :to="`/article/${article.id}/practice`" class="btn btn-primary">
          <PenLine :size="15" /> 做作业
        </RouterLink>
      </div>
    </header>

    <div class="reader-tabs no-print">
      <RouterLink :to="`/article/${article.id}/read`" class="tab is-active">精读</RouterLink>
      <RouterLink :to="`/article/${article.id}/practice`" class="tab">作业</RouterLink>
      <div class="tab-progress">
        <RingProgress :value="reader.progressPct" :size="30" :stroke="4" />
        <span>{{ reader.viewedCount }}/{{ article.sentenceCount ?? reader.sentences.length }} 句</span>
      </div>
    </div>

    <div class="hover-bar no-print">
      <div class="hover-bar__spacer"></div>
      <HoverSummary
        :sentence="hoveredSentence"
        :annotations="hoveredAnnotations"
        :word="hoveredWord"
        :sentence-index="hoveredSentenceIndex"
        @focus="focusHovered"
      />
    </div>

    <div class="reader-grid">
      <div ref="articleRef" class="article-column">
        <ArticleText
          ref="articleText"
          :article="article"
          :active-sentence-id="reader.activeSentenceId"
          :active-word-key="reader.activeWordKey"
          :annotation-counts="annotationCounts"
          :revealed="reader.revealed"
          :show-all-translations="reader.showAllTranslations"
          @select-sentence="selectSentence"
          @select-word="selectWord"
          @close-translation="closeTranslation"
          @hover-sentence="onHoverSentence"
          @hover-word="onHoverWord"
        />
      </div>

      <aside class="notes-lane">
        <div ref="laneRef" class="notes-body">
          <Teleport to="body">
            <div v-if="activeWordEntry" class="focus-word-card">
              <WordNoteCard
                :entry="activeWordEntry"
                :state="reader.vocabState[termKey(activeWordEntry.term)]"
                :pinned="reader.pinnedWords.has(termKey(activeWordEntry.term))"
                @close="closeWord(termKey(activeWordEntry.term))"
                @toggle-pin="togglePin(termKey(activeWordEntry.term))"
                @toggle-star="toggleStar(termKey(activeWordEntry.term))"
                @toggle-mastered="toggleMastered(termKey(activeWordEntry.term))"
              />
            </div>
          </Teleport>

          <Teleport to="body">
            <div
              v-if="!activeWordEntry && notePanelSentenceId && activeSentenceAnnotations.length"
              class="focus-note-panel"
            >
              <header class="focus-note-head">
                <div class="focus-note-title">
                  <span class="focus-note-eyebrow">SENTENCE NOTES</span>
                  <strong>第 {{ notePanelSentenceIndex }} 句</strong>
                </div>
                <button
                  type="button"
                  class="focus-note-close"
                  aria-label="关闭笔记卡片"
                  @click="closeNotePanel"
                >
                  <X :size="14" />
                </button>
              </header>

              <div class="focus-note-list">
                <NoteCard
                  v-for="annotation in activeSentenceAnnotations"
                  :key="annotation.id"
                  :annotation="annotation"
                />
              </div>
            </div>
          </Teleport>

          <NotesLane
            :article="article"
            :active-sentence-id="reader.activeSentenceId"
            :active-word-key="reader.activeWordKey"
            :active-word-sentence-id="reader.activeWordSentenceId"
            :pinned-words="reader.pinnedWords"
            :show-all-notes="reader.showAllNotes"
            :hovered-sentence-id="hoveredSentenceId"
            :hovered-word-key="hoveredWordKey"
            :annotations-by-sentence="reader.annotationsBySentence"
            :vocab-by-sentence="reader.vocabBySentence"
            :vocab-state="reader.vocabState"
            :floating-word-id="activeWordEntry?.id ?? null"
            :floating-note-sentence-id="notePanelSentenceId"
            @layout="schedule"
            @close-word="closeWord"
            @toggle-pin="togglePin"
            @toggle-star="toggleStar"
            @toggle-mastered="toggleMastered"
          />
        </div>
      </aside>
    </div>

    <section v-if="article.readingQuestions?.length" class="reading-section">
      <div class="section-head">
        <div>
          <p class="eyebrow">READING COMPREHENSION</p>
          <h2 class="display">阅读题 · 答案与解析</h2>
        </div>
        <p>答案解析直接展开，点 <span class="mono">第 n 句</span> 回到原文</p>
      </div>

      <ReadingQuestions
        :questions="article.readingQuestions"
        :sentence-index-by-id="sentenceIndexById"
        :vocabulary="article.vocabulary"
        @locate="locateSentence"
        @select-word="selectWord"
      />
    </section>

    <section class="vocab-section">
      <div class="section-head">
        <div>
          <p class="eyebrow">VOCABULARY</p>
          <h2 class="display">Vocabulary in Context</h2>
        </div>
        <p>点开 <span class="mono">+ 扩展</span> 看成组笔记</p>
      </div>

      <VocabTable
        :entries="article.vocabulary"
        :vocab-state="reader.vocabState"
        :active-word-key="reader.activeWordKey"
        @select-word="selectWordFromTable"
        @toggle-star="toggleStar"
        @toggle-mastered="toggleMastered"
      />
    </section>
  </div>
</template>

<style scoped>
.reader-page {
  display: flex;
  flex-direction: column;
}

.reader-head {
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
  font-size: clamp(30px, 4.2vw, 50px);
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

.head-actions .btn.is-on {
  color: var(--accent);
  border-color: rgba(62, 224, 198, 0.35);
  background: rgba(62, 224, 198, 0.08);
}

.reader-tabs {
  display: flex;
  align-items: center;
  gap: 4px;
  width: fit-content;
  margin: 30px 0 30px;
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
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: 10px;
  padding-right: 12px;
  color: var(--muted);
  font-size: 11px;
}

.reader-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 56px;
  align-items: start;
}

.hover-bar {
  position: sticky;
  top: 76px;
  z-index: 20;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 56px;
  align-items: start;
  margin-bottom: 18px;
  pointer-events: none;
}

.hover-bar__spacer {
  pointer-events: none;
}

.hover-bar :deep(.hover-summary) {
  grid-column: 2;
}

.article-column {
  min-width: 0;
}

.notes-lane {
  position: relative;
  min-height: 640px;
}

.notes-body {
  position: relative;
  min-height: 640px;
}

.notes-body::before {
  content: "";
  position: absolute;
  top: 4px;
  bottom: 0;
  left: 10px;
  border-left: 1px dashed rgba(246, 180, 92, 0.26);
}

.notes-body :deep(.note-group) {
  left: 28px;
}

.focus-word-card {
  position: fixed;
  top: 172px;
  right: max(20px, calc((100vw - 1240px) / 2 + 20px));
  z-index: 90;
  width: min(360px, calc(100vw - 40px));
  margin: 0;
}

.focus-word-card :deep(.word-card) {
  max-height: calc(100vh - 196px);
  overflow-y: auto;
  background: linear-gradient(180deg, rgba(22, 38, 60, 0.98), rgba(16, 29, 48, 0.98));
  box-shadow: 0 18px 44px rgba(0, 0, 0, 0.42);
}

.focus-note-panel {
  position: fixed;
  top: 172px;
  right: max(20px, calc((100vw - 1240px) / 2 + 20px));
  z-index: 90;
  width: min(380px, calc(100vw - 40px));
  max-height: calc(100vh - 196px);
  overflow-y: auto;
  padding: 14px;
  border: 1px solid rgba(246, 180, 92, 0.28);
  border-radius: 14px;
  background: linear-gradient(180deg, rgba(22, 38, 60, 0.98), rgba(16, 29, 48, 0.98));
  box-shadow: 0 18px 44px rgba(0, 0, 0, 0.42);
}

.focus-note-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.focus-note-title {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.focus-note-eyebrow {
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--warm);
}

.focus-note-title strong {
  font-size: 13px;
  color: var(--text);
}

.focus-note-close {
  display: inline-grid;
  place-items: center;
  width: 26px;
  height: 26px;
  padding: 0;
  border: 1px solid rgba(246, 180, 92, 0.24);
  border-radius: 8px;
  background: rgba(246, 180, 92, 0.08);
  color: var(--warm);
  transition: background 0.18s ease, border-color 0.18s ease;
}

.focus-note-close:hover {
  background: rgba(246, 180, 92, 0.16);
  border-color: rgba(246, 180, 92, 0.45);
}

.focus-note-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.vocab-section {
  margin-top: 64px;
  padding-top: 34px;
  border-top: 1px solid var(--line);
}

.reading-section {
  margin-top: 64px;
  padding-top: 34px;
  border-top: 1px solid var(--line);
}

.reader-state {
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

.skeleton-reader {
  display: flex;
  flex-direction: column;
  gap: 14px;
  max-width: 760px;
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
  width: 54%;
  height: 38px;
}

.skeleton-line.short {
  width: 38%;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (max-width: 1120px) {
  .reader-grid {
    grid-template-columns: minmax(0, 1fr) 300px;
    gap: 36px;
  }

  .hover-bar {
    grid-template-columns: minmax(0, 1fr) 300px;
    gap: 36px;
  }
}

@media (max-width: 900px) {
  .reader-head {
    grid-template-columns: 1fr;
    align-items: start;
  }

  .head-actions {
    justify-content: flex-start;
  }

  .reader-grid {
    display: block;
  }

  .hover-bar {
    display: none;
  }

  .notes-lane {
    min-height: 0;
    margin-top: 34px;
    padding-top: 20px;
    border-top: 1px dashed rgba(246, 180, 92, 0.26);
  }

  .notes-body {
    min-height: 0 !important;
    height: auto !important;
  }

  .notes-body::before {
    display: none;
  }

  .notes-body :deep(.note-group) {
    position: static;
    left: 0;
    transform: none !important;
    margin-bottom: 16px;
  }

  .focus-word-card {
    position: fixed;
    top: auto;
    left: 12px;
    right: 12px;
    bottom: 12px;
    width: auto;
    z-index: 90;
    margin: 0;
  }

  .focus-word-card :deep(.word-card) {
    max-height: 52vh;
    overflow-y: auto;
    background: linear-gradient(180deg, rgba(22, 38, 60, 0.99), rgba(16, 29, 48, 0.99));
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.62);
  }

  .focus-note-panel {
    position: fixed;
    top: auto;
    left: 12px;
    right: 12px;
    bottom: 12px;
    width: auto;
    max-height: 52vh;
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

  .vocab-section {
    margin-top: 44px;
  }

  .reading-section {
    margin-top: 44px;
  }
}
</style>
