<script setup lang="ts">
import { Sparkles } from 'lucide-vue-next'
import { computed, nextTick, reactive, watch } from 'vue'
import type { Annotation, Article, Sentence, VocabState, VocabularyEntry } from '../api'
import { termKey } from '../utils'
import NoteCard from './NoteCard.vue'
import WordNoteCard from './WordNoteCard.vue'

interface NoteGroup {
  sentence: Sentence
  annotations: Annotation[]
  words: VocabularyEntry[]
}

const props = defineProps<{
  article: Article
  activeSentenceId: string | null
  activeWordKey: string | null
  activeWordSentenceId: string | null
  pinnedWords: Set<string>
  showAllNotes: boolean
  hoveredSentenceId: string | null
  hoveredWordKey: string | null
  annotationsBySentence: Record<string, Annotation[]>
  vocabBySentence: Record<string, VocabularyEntry[]>
  vocabState: Record<string, VocabState>
  floatingWordId?: string | null
  floatingNoteSentenceId?: string | null
}>()

const emit = defineEmits<{
  (event: 'close-word', key: string): void
  (event: 'toggle-pin', key: string): void
  (event: 'toggle-star', key: string): void
  (event: 'toggle-mastered', key: string): void
  (event: 'layout'): void
}>()

const expanded = reactive<Record<string, boolean>>({})

watch(
  () => props.showAllNotes,
  () => {
    for (const key of Object.keys(expanded)) delete expanded[key]
  },
)

const groups = computed<NoteGroup[]>(() => {
  const result: NoteGroup[] = []

  for (const paragraph of props.article.paragraphs) {
    for (const sentence of paragraph.sentences) {
      const annotations = (props.annotationsBySentence[sentence.id] ?? []).filter(
        () => sentence.id !== props.floatingNoteSentenceId,
      )
      const anchorWords = (props.vocabBySentence[sentence.id] ?? []).filter((entry) => {
        const key = termKey(entry.term)
        return props.showAllNotes || props.pinnedWords.has(key)
      })

      const activeEntry = props.article.vocabulary.find(
        (entry) =>
          termKey(entry.term) === props.activeWordKey &&
          props.activeWordSentenceId === sentence.id,
      )

      const words = [...anchorWords]
      if (activeEntry && !words.some((entry) => entry.id === activeEntry.id)) {
        words.push(activeEntry)
      }

      const visibleWords = props.floatingWordId
        ? words.filter((entry) => entry.id !== props.floatingWordId)
        : words

      if (annotations.length === 0 && visibleWords.length === 0) continue

      result.push({ sentence, annotations, words: visibleWords })
    }
  }

  return result
})

function isExpanded(cardId: string, sentenceId: string): boolean {
  if (props.showAllNotes) return true
  if (sentenceId === props.activeSentenceId) return true
  return Boolean(expanded[cardId])
}

function toggleCard(cardId: string): void {
  expanded[cardId] = !expanded[cardId]
  nextTick(() => emit('layout'))
}

function isAnnotationHighlighted(sentenceId: string): boolean {
  return props.hoveredSentenceId === sentenceId && !props.hoveredWordKey
}

function isWordHighlighted(entry: VocabularyEntry, sentenceId: string): boolean {
  const key = termKey(entry.term)
  if (props.hoveredWordKey) return props.hoveredWordKey === key
  return props.hoveredSentenceId === sentenceId
}
</script>

<template>
  <div class="note-groups">
    <div
      v-for="group in groups"
      :key="group.sentence.id"
      class="note-group"
      :data-sentence-id="group.sentence.id"
    >
      <NoteCard
        v-for="annotation in group.annotations"
        :key="annotation.id"
        :annotation="annotation"
        :collapsed="!isExpanded(annotation.id, group.sentence.id)"
        :highlighted="isAnnotationHighlighted(group.sentence.id)"
        @expand="toggleCard(annotation.id)"
      />

      <WordNoteCard
        v-for="entry in group.words"
        :key="entry.id"
        :entry="entry"
        :state="vocabState[termKey(entry.term)]"
        :pinned="pinnedWords.has(termKey(entry.term))"
        :collapsed="!isExpanded(entry.id, group.sentence.id)"
        :highlighted="isWordHighlighted(entry, group.sentence.id)"
        @expand="toggleCard(entry.id)"
        @close="emit('close-word', termKey(entry.term))"
        @toggle-pin="emit('toggle-pin', termKey(entry.term))"
        @toggle-star="emit('toggle-star', termKey(entry.term))"
        @toggle-mastered="emit('toggle-mastered', termKey(entry.term))"
      />
    </div>

    <div v-if="groups.length === 0" class="lane-empty">
      <Sparkles :size="17" />
      <p>译文在句下；点青色词看扩展笔记。</p>
    </div>
  </div>
</template>

<style scoped>
.note-groups {
  position: relative;
}

.note-group {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  transition: transform 0.24s cubic-bezier(0.2, 0.8, 0.2, 1);
  will-change: transform;
}

.lane-empty {
  position: absolute;
  top: 6px;
  left: 0;
  right: 0;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
  padding: 14px;
  border: 1px dashed rgba(148, 180, 216, 0.2);
  border-radius: 12px;
  color: var(--muted);
}

.lane-empty p {
  margin: 0;
  font-size: 12px;
  line-height: 1.6;
}
</style>
