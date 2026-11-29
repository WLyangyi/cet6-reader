<script setup lang="ts">
import { computed, ref } from 'vue'
import type { Article, VocabularyEntry } from '../api'
import { termKey } from '../utils'
import TranslationCard from './TranslationCard.vue'

const props = defineProps<{
  article: Article
  activeSentenceId: string | null
  activeWordKey: string | null
  annotationCounts: Record<string, number>
  revealed: Set<string>
  showAllTranslations: boolean
}>()

const emit = defineEmits<{
  (event: 'select-sentence', sentenceId: string): void
  (event: 'select-word', key: string, sentenceId: string): void
  (event: 'close-translation', sentenceId: string): void
  (event: 'hover-sentence', sentenceId: string | null): void
  (event: 'hover-word', key: string | null, sentenceId: string | null): void
}>()

const rootRef = ref<HTMLElement | null>(null)

function getSentenceElement(sentenceId: string): HTMLElement | null {
  if (!rootRef.value) return null
  return rootRef.value.querySelector<HTMLElement>(`[data-sentence-id="${sentenceId}"]`)
}

defineExpose({ getSentenceElement })

const entryBySurface = computed(() => {
  const map = new Map<string, VocabularyEntry>()
  for (const entry of props.article.vocabulary) {
    const forms = entry.surfaceForms?.length ? entry.surfaceForms : [entry.term]
    for (const form of forms) {
      map.set(form.toLowerCase(), entry)
    }
  }
  return map
})

const pattern = computed<RegExp | null>(() => {
  const forms = [...entryBySurface.value.keys()].sort((a, b) => b.length - a.length)
  if (forms.length === 0) return null
  const escaped = forms.map((form) => form.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  return new RegExp(`(?<![A-Za-z])(${escaped.join('|')})(?![A-Za-z])`, 'gi')
})

interface Segment {
  text: string
  entry?: VocabularyEntry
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
    segments.push({ text: surface, entry: entryBySurface.value.get(surface.toLowerCase()) })
    lastIndex = index + surface.length
  }
  if (lastIndex < text.length) segments.push({ text: text.slice(lastIndex) })
  return segments
}
</script>

<template>
  <div ref="rootRef" class="article-flow">
    <div v-for="paragraph in article.paragraphs" :key="paragraph.id" class="paragraph">
      <template v-for="sentence in paragraph.sentences" :key="sentence.id">
        <span
          class="sentence"
          :class="{ 'is-active': activeSentenceId === sentence.id }"
          :data-sentence-id="sentence.id"
          @click="emit('select-sentence', sentence.id)"
          @mouseenter="emit('hover-sentence', sentence.id)"
          @mouseleave="emit('hover-sentence', null)"
        >
          <template
            v-for="(segment, index) in segmentsFor(sentence.text)"
            :key="`${sentence.id}-${index}`"
          >
            <button
              v-if="segment.entry"
              type="button"
              class="vocab-hit"
              :class="{ 'is-open': activeWordKey === termKey(segment.entry.term) }"
              @click.stop="emit('select-word', termKey(segment.entry.term), sentence.id)"
              @mouseenter.stop="
                emit('hover-word', termKey(segment.entry.term), sentence.id)
              "
              @mouseleave.stop="emit('hover-word', null, sentence.id)"
            >
              {{ segment.text }}
            </button>
            <template v-else>{{ segment.text }}</template>
          </template>
        </span>

        <button
          v-if="annotationCounts[sentence.id]"
          type="button"
          class="note-marker"
          :aria-label="`第 ${annotationCounts[sentence.id]} 条笔记`"
          @click.stop="emit('select-sentence', sentence.id)"
          @mouseenter="emit('hover-sentence', sentence.id)"
          @mouseleave="emit('hover-sentence', null)"
        >
          {{ annotationCounts[sentence.id] }}
        </button>

        <TranslationCard
          v-if="showAllTranslations || revealed.has(sentence.id)"
          :sentence="sentence"
          :closable="!showAllTranslations"
          @close="emit('close-translation', sentence.id)"
          @mouseenter="emit('hover-sentence', sentence.id)"
          @mouseleave="emit('hover-sentence', null)"
        />
        <span v-else class="sentence-gap"> </span>
      </template>
    </div>
  </div>
</template>

<style scoped>
.article-flow {
  max-width: var(--max-read);
  color: var(--text);
  font-size: 19px;
  line-height: 1.92;
  letter-spacing: 0.004em;
}

.paragraph {
  margin: 0 0 1.55em;
}

.sentence {
  border-radius: 6px;
  padding: 2px 1px;
  cursor: pointer;
  transition: background 0.2s ease, box-shadow 0.2s ease;
}

.sentence:hover {
  background: rgba(148, 180, 216, 0.05);
}

.sentence.is-active {
  background: rgba(62, 224, 198, 0.07);
  box-shadow: inset 0 -1px 0 rgba(62, 224, 198, 0.28);
}

.vocab-hit {
  display: inline;
  padding: 0 1px;
  border: 0;
  border-radius: 4px;
  background: transparent;
  color: var(--text);
  font: inherit;
  text-decoration: underline;
  text-decoration-color: rgba(62, 224, 198, 0.5);
  text-decoration-thickness: 1.5px;
  text-underline-offset: 4px;
  transition: color 0.18s ease, background 0.18s ease, text-decoration-color 0.18s ease;
}

.vocab-hit:hover {
  color: #d9fff8;
  background: rgba(62, 224, 198, 0.1);
  text-decoration-color: var(--accent);
}

.vocab-hit.is-open {
  color: #e6fffb;
  background: rgba(62, 224, 198, 0.16);
  text-decoration-color: var(--accent);
  box-shadow: 0 0 0 1px rgba(62, 224, 198, 0.2);
}

.note-marker {
  display: inline-grid;
  place-items: center;
  min-width: 18px;
  height: 18px;
  margin-left: 4px;
  margin-right: 5px;
  padding: 0 4px;
  border: 1px solid rgba(246, 180, 92, 0.35);
  border-radius: 6px;
  background: rgba(246, 180, 92, 0.12);
  color: var(--warm);
  font-size: 10px;
  font-weight: 750;
  line-height: 1;
  vertical-align: super;
  transition: background 0.18s ease, border-color 0.18s ease;
}

.note-marker:hover {
  background: rgba(246, 180, 92, 0.22);
  border-color: rgba(246, 180, 92, 0.55);
}

.paragraph:first-child .sentence:first-child::first-letter {
  float: left;
  padding: 0.08em 0.12em 0 0;
  color: var(--accent);
  font-family: var(--font-display);
  font-size: 3.05em;
  line-height: 0.82;
}

@media (prefers-reduced-motion: reduce) {
  .sentence,
  .vocab-hit,
  .note-marker {
    transition: none;
  }
}
</style>
