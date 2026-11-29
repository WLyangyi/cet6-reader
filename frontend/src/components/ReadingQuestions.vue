<script setup lang="ts">
import { Check, Crosshair } from 'lucide-vue-next'
import { computed, ref } from 'vue'
import type { ReadingQuestion, VocabularyEntry } from '../api'
import { useSettingsStore } from '../stores/settings'
import { termKey } from '../utils'
import AudioButton from './AudioButton.vue'
import ExpansionGroups from './ExpansionGroups.vue'

const props = defineProps<{
  questions: ReadingQuestion[]
  sentenceIndexById: Record<string, number>
  vocabulary: VocabularyEntry[]
}>()

const emit = defineEmits<{
  (event: 'locate', sentenceId: string): void
  (event: 'select-word', key: string, sentenceId: string): void
}>()

const settings = useSettingsStore()

interface SurfaceMatch {
  kind: 'article' | 'question'
  term: string
  entry?: VocabularyEntry
  questionId?: string
  cardIndex?: number
}

const rootRef = ref<HTMLElement | null>(null)
const flashedCard = ref<string | null>(null)

const surfaceMatches = computed(() => {
  const map = new Map<string, SurfaceMatch>()

  for (const question of props.questions) {
    for (const [cardIndex, card] of (question.wordCards ?? []).entries()) {
      const forms = card.surfaceForms?.length ? card.surfaceForms : [card.term]
      for (const form of forms) {
        map.set(form.toLowerCase(), {
          kind: 'question',
          term: card.term,
          questionId: question.id,
          cardIndex,
        })
      }
    }
  }

  for (const entry of props.vocabulary) {
    const forms = entry.surfaceForms?.length ? entry.surfaceForms : [entry.term]
    for (const form of forms) {
      map.set(form.toLowerCase(), { kind: 'article', term: entry.term, entry })
    }
  }

  return map
})

const pattern = computed<RegExp | null>(() => {
  const forms = [...surfaceMatches.value.keys()].sort((a, b) => b.length - a.length)
  if (forms.length === 0) return null
  const escaped = forms.map((form) => form.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  return new RegExp(`(?<![A-Za-z])(${escaped.join('|')})(?![A-Za-z])`, 'gi')
})

interface Segment {
  text: string
  match?: SurfaceMatch
}

function segmentsFor(text: string): Segment[] {
  const expression = pattern.value
  if (!expression) return [{ text }]

  const segments: Segment[] = []
  let lastIndex = 0
  for (const match of text.matchAll(expression)) {
    const index = match.index ?? 0
    if (index > lastIndex) segments.push({ text: text.slice(lastIndex, index) })
    const surface = match[0]
    segments.push({ text: surface, match: surfaceMatches.value.get(surface.toLowerCase()) })
    lastIndex = index + surface.length
  }
  if (lastIndex < text.length) segments.push({ text: text.slice(lastIndex) })
  return segments
}

function onMatchClick(match: SurfaceMatch, questionId: string): void {
  if (match.kind === 'article' && match.entry) {
    emit('select-word', termKey(match.entry.term), match.entry.sentenceId)
    return
  }

  if (match.kind === 'question' && match.questionId === questionId && match.cardIndex != null) {
    const cardKey = `${questionId}-${match.cardIndex}`
    const target = rootRef.value?.querySelector<HTMLElement>(`[data-qcard="${cardKey}"]`)
    if (!target) return
    target.scrollIntoView({ behavior: 'smooth', block: 'center' })
    flashedCard.value = cardKey
    window.setTimeout(() => {
      if (flashedCard.value === cardKey) flashedCard.value = null
    }, 1400)
  }
}

function answerOption(question: ReadingQuestion) {
  return question.options.find((option) => option.label === question.answer)
}
</script>

<template>
  <div ref="rootRef" class="reading-list">
    <article v-for="question in questions" :key="question.id" class="reading-card">
      <header class="question-head">
        <span class="question-number">{{ question.number ?? 'Q' }}</span>
        <div class="question-stems">
          <p class="question-stem">
            <template
              v-for="(segment, index) in segmentsFor(question.stem)"
              :key="`${question.id}-stem-${index}`"
            >
              <button
                v-if="segment.match"
                type="button"
                class="question-vocab-hit"
                :class="{ 'is-card-only': segment.match.kind === 'question' }"
                @click.stop="onMatchClick(segment.match, question.id)"
              >
                {{ segment.text }}
              </button>
              <template v-else>{{ segment.text }}</template>
            </template>
          </p>
          <p v-if="question.stemZh" class="question-stem-zh">{{ question.stemZh }}</p>
        </div>
      </header>

      <ul class="option-list">
        <li
          v-for="option in question.options"
          :key="option.label"
          class="option-row"
          :class="{ 'is-correct': option.label === question.answer }"
        >
          <span class="option-label">{{ option.label }}</span>
          <div class="option-body">
            <p class="option-text">
              <template
                v-for="(segment, index) in segmentsFor(option.text)"
                :key="`${question.id}-${option.label}-${index}`"
              >
                <button
                  v-if="segment.match"
                  type="button"
                  class="question-vocab-hit"
                  :class="{ 'is-card-only': segment.match.kind === 'question' }"
                  @click.stop="onMatchClick(segment.match, question.id)"
                >
                  {{ segment.text }}
                </button>
                <template v-else>{{ segment.text }}</template>
              </template>
            </p>
            <p v-if="option.textZh" class="option-zh">{{ option.textZh }}</p>
          </div>
          <Check v-if="option.label === question.answer" :size="15" class="option-check" />
        </li>
      </ul>

      <div class="answer-box">
        <div class="answer-line">
          <span class="answer-tag">答案</span>
          <span class="answer-label">{{ question.answer }}</span>
          <span class="answer-text">
            <template
              v-for="(segment, index) in segmentsFor(answerOption(question)?.text ?? '')"
              :key="`${question.id}-answer-${index}`"
            >
              <button
                v-if="segment.match"
                type="button"
                class="question-vocab-hit"
                :class="{ 'is-card-only': segment.match.kind === 'question' }"
                @click.stop="onMatchClick(segment.match, question.id)"
              >
                {{ segment.text }}
              </button>
              <template v-else>{{ segment.text }}</template>
            </template>
          </span>
        </div>
        <p v-if="answerOption(question)?.textZh" class="answer-zh">
          答案译文：{{ answerOption(question)?.textZh }}
        </p>

        <div class="explain-line">
          <span class="explain-tag">解析</span>
          <p class="explain-text">
            <template
              v-for="(segment, index) in segmentsFor(question.explanation)"
              :key="`${question.id}-explain-${index}`"
            >
              <button
                v-if="segment.match"
                type="button"
                class="question-vocab-hit"
                :class="{ 'is-card-only': segment.match.kind === 'question' }"
                @click.stop="onMatchClick(segment.match, question.id)"
              >
                {{ segment.text }}
              </button>
              <template v-else>{{ segment.text }}</template>
            </template>
          </p>
        </div>

        <div v-if="question.sourceSentenceIds?.length" class="locate-line">
          <span class="locate-label">原文定位</span>
          <button
            v-for="sentenceId in question.sourceSentenceIds"
            :key="sentenceId"
            type="button"
            class="locate-btn"
            @click="emit('locate', sentenceId)"
          >
            <Crosshair :size="12" />
            第 {{ sentenceIndexById[sentenceId] ?? '?' }} 句
          </button>
        </div>
      </div>

      <div v-if="question.wordCards?.length" class="question-vocab">
        <p class="question-vocab-title">题内词汇卡片</p>
        <div class="question-vocab-list">
          <div
            v-for="(card, cardIndex) in question.wordCards"
            :key="card.term"
            class="question-word-card"
            :class="{ 'is-flash': flashedCard === `${question.id}-${cardIndex}` }"
            :data-qcard="`${question.id}-${cardIndex}`"
          >
            <div class="question-word-head">
              <span class="question-word-term">{{ card.term }}</span>
              <span v-if="card.pos" class="question-word-pos">{{ card.pos }}</span>
              <span v-if="card.ipa" class="question-word-ipa">{{ card.ipa }}</span>
              <AudioButton :text="card.term" :size="13" />
            </div>

            <p class="question-word-meaning">{{ card.meaningInContext }}</p>
            <p v-if="settings.zhHints && card.zhHint" class="question-word-zh">{{ card.zhHint }}</p>
            <p v-if="card.collocation" class="question-word-line">
              <span class="question-word-label">搭配</span>
              <span>{{ card.collocation }}</span>
            </p>
            <p v-if="card.example" class="question-word-example">{{ card.example }}</p>
            <p v-if="card.note" class="question-word-note">{{ card.note }}</p>

            <ExpansionGroups v-if="card.expansionGroups?.length" :groups="card.expansionGroups" />
          </div>
        </div>
      </div>
    </article>
  </div>
</template>

<style scoped>
.reading-list {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.reading-card {
  padding: 22px 24px 24px;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: linear-gradient(180deg, rgba(16, 29, 48, 0.62), rgba(10, 18, 31, 0.42));
}

.question-head {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.question-number {
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  min-width: 34px;
  height: 34px;
  padding: 0 9px;
  border-radius: 10px;
  border: 1px solid rgba(62, 224, 198, 0.28);
  background: rgba(62, 224, 198, 0.08);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 700;
}

.question-stems {
  min-width: 0;
}

.question-stem {
  margin: 0;
  font-size: 16.5px;
  font-weight: 600;
  line-height: 1.55;
  color: var(--text);
}

.question-stem-zh {
  margin: 5px 0 0;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--muted);
}

.question-vocab-hit {
  display: inline;
  padding: 0 1px;
  border: 0;
  border-radius: 4px;
  background: transparent;
  color: inherit;
  font: inherit;
  line-height: inherit;
  text-align: inherit;
  text-decoration: underline;
  text-decoration-color: rgba(62, 224, 198, 0.5);
  text-decoration-thickness: 1.5px;
  text-underline-offset: 3px;
  cursor: pointer;
  transition: color 0.18s ease, background 0.18s ease, text-decoration-color 0.18s ease;
}

.question-vocab-hit:hover {
  color: #d9fff8;
  background: rgba(62, 224, 198, 0.1);
  text-decoration-color: var(--accent);
}

.question-vocab-hit.is-card-only {
  text-decoration-style: dotted;
  text-decoration-color: rgba(246, 180, 92, 0.62);
}

.question-vocab-hit.is-card-only:hover {
  color: var(--warm);
  background: rgba(246, 180, 92, 0.1);
  text-decoration-color: var(--warm);
}

.question-word-card.is-flash {
  border-color: rgba(246, 180, 92, 0.8);
  box-shadow: 0 0 0 1px rgba(246, 180, 92, 0.22), 0 0 26px rgba(246, 180, 92, 0.16);
}

.option-list {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin: 16px 0 0;
  padding: 0;
  list-style: none;
}

.option-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 12px;
  border: 1px solid rgba(148, 180, 216, 0.12);
  border-radius: 11px;
  background: rgba(7, 13, 23, 0.26);
  transition: border-color 0.18s ease, background 0.18s ease;
}

.option-row.is-correct {
  border-color: rgba(62, 224, 198, 0.42);
  background: rgba(62, 224, 198, 0.08);
}

.option-label {
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: rgba(148, 180, 216, 0.1);
  color: var(--text-2);
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 700;
}

.option-row.is-correct .option-label {
  background: rgba(62, 224, 198, 0.18);
  color: var(--accent);
}

.option-body {
  min-width: 0;
}

.option-text {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.55;
  color: var(--text-2);
}

.option-row.is-correct .option-text {
  color: var(--text);
}

.option-zh {
  margin: 3px 0 0;
  font-size: 11.5px;
  line-height: 1.5;
  color: var(--muted);
}

.option-check {
  flex: 0 0 auto;
  margin-left: auto;
  margin-top: 2px;
  color: var(--accent);
}

.answer-box {
  margin-top: 16px;
  padding: 14px 16px;
  border-radius: 12px;
  border-left: 2px solid rgba(246, 180, 92, 0.6);
  background: rgba(246, 180, 92, 0.06);
}

.answer-line {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 8px;
}

.answer-tag,
.explain-tag {
  flex: 0 0 auto;
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--warm);
}

.answer-label {
  color: var(--warm);
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 750;
}

.answer-text {
  font-size: 13px;
  line-height: 1.55;
  color: var(--text);
}

.answer-zh {
  margin: 6px 0 0;
  font-size: 11.5px;
  line-height: 1.55;
  color: var(--muted);
}

.explain-line {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(148, 180, 216, 0.12);
}

.explain-tag {
  padding-top: 2px;
}

.explain-text {
  margin: 0;
  font-size: 12.5px;
  line-height: 1.75;
  color: var(--text-2);
}

.locate-line {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 7px;
  margin-top: 10px;
}

.locate-label {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--muted);
}

.locate-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 8px;
  border: 1px solid rgba(122, 162, 255, 0.24);
  border-radius: 999px;
  background: rgba(122, 162, 255, 0.08);
  color: var(--accent-2);
  font-size: 10.5px;
  transition: background 0.18s ease, border-color 0.18s ease;
}

.locate-btn:hover {
  background: rgba(122, 162, 255, 0.16);
  border-color: rgba(122, 162, 255, 0.45);
}

.question-vocab {
  margin-top: 18px;
  padding-top: 14px;
  border-top: 1px dashed rgba(148, 180, 216, 0.16);
}

.question-vocab-title {
  margin: 0 0 10px;
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
}

.question-vocab-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 10px;
}

.question-word-card {
  padding: 12px 14px;
  border: 1px solid rgba(62, 224, 198, 0.18);
  border-left: 2px solid rgba(62, 224, 198, 0.62);
  border-radius: 12px;
  background: linear-gradient(180deg, rgba(62, 224, 198, 0.07), rgba(62, 224, 198, 0.02));
}

.question-word-head {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.question-word-term {
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 600;
  color: var(--text);
}

.question-word-pos,
.question-word-ipa {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--muted);
}

.question-word-meaning {
  margin: 7px 0 0;
  font-size: 12px;
  line-height: 1.6;
  color: var(--text);
}

.question-word-zh {
  margin: 3px 0 0;
  font-size: 11px;
  color: var(--muted);
}

.question-word-line {
  display: flex;
  gap: 8px;
  margin: 7px 0 0;
  font-size: 11.5px;
  line-height: 1.55;
  color: var(--text-2);
}

.question-word-label {
  flex: 0 0 auto;
  padding-top: 2px;
  color: var(--accent-2);
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.1em;
}

.question-word-example {
  margin: 7px 0 0;
  padding-left: 10px;
  border-left: 1px solid rgba(148, 180, 216, 0.2);
  font-size: 11.5px;
  line-height: 1.6;
  font-style: italic;
  color: var(--text-2);
}

.question-word-note {
  margin: 7px 0 0;
  padding: 7px 9px;
  border-radius: 8px;
  border-left: 2px solid rgba(246, 180, 92, 0.45);
  background: rgba(246, 180, 92, 0.08);
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--warm);
}

@media (max-width: 620px) {
  .reading-card {
    padding: 18px 16px;
  }

  .question-vocab-list {
    grid-template-columns: 1fr;
  }
}
</style>
