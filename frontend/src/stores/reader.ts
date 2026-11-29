import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import {
  api,
  type Annotation,
  type ArticlePayload,
  type Progress,
  type Score,
  type Sentence,
  type VocabState,
  type VocabularyEntry,
} from '../api'
import { percent, termKey } from '../utils'

export const useReaderStore = defineStore('reader', () => {
  const article = ref<ArticlePayload | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const activeSentenceId = ref<string | null>(null)
  const revealed = ref<Set<string>>(new Set())
  const showAllTranslations = ref(false)

  const activeWordKey = ref<string | null>(null)
  const activeWordSentenceId = ref<string | null>(null)
  const pinnedWords = ref<Set<string>>(new Set())
  const showAllNotes = ref(false)

  const viewedIds = ref<Set<string>>(new Set())
  const vocabState = ref<Record<string, VocabState>>({})
  const score = ref<Score | null>(null)
  const progress = ref<Progress | null>(null)

  let saveTimer: ReturnType<typeof setTimeout> | null = null

  const sentences = computed<Sentence[]>(
    () => article.value?.paragraphs.flatMap((paragraph) => paragraph.sentences) ?? [],
  )

  const sentenceById = computed(
    () => new Map(sentences.value.map((sentence) => [sentence.id, sentence])),
  )

  const vocabBySentence = computed<Record<string, VocabularyEntry[]>>(() => {
    const map: Record<string, VocabularyEntry[]> = {}
    for (const entry of article.value?.vocabulary ?? []) {
      if (!map[entry.sentenceId]) map[entry.sentenceId] = []
      map[entry.sentenceId].push(entry)
    }
    return map
  })

  const annotationsBySentence = computed<Record<string, Annotation[]>>(() => {
    const map: Record<string, Annotation[]> = {}
    for (const annotation of article.value?.annotations ?? []) {
      if (!map[annotation.sentenceId]) map[annotation.sentenceId] = []
      map[annotation.sentenceId].push(annotation)
    }
    return map
  })

  const viewedCount = computed(() => viewedIds.value.size)
  const progressPct = computed(() => percent(viewedIds.value.size, sentences.value.length))
  const vocabCount = computed(() => article.value?.vocabulary.length ?? 0)
  const noteCount = computed(() => article.value?.annotations.length ?? 0)

  function defaultState(key: string): VocabState {
    return {
      term_key: key,
      starred: false,
      mastered: false,
      seen_count: 0,
      correct_count: 0,
      last_seen_at: null,
    }
  }

  async function load(id: string): Promise<void> {
    loading.value = true
    error.value = null
    try {
      const data = await api.getArticle(id)
      article.value = data
      score.value = data.score
      progress.value = data.progress
      vocabState.value = data.vocabState ?? {}
      viewedIds.value = new Set(data.progress.viewed_ids ?? [])
      revealed.value = new Set()
      pinnedWords.value = new Set()
      activeWordKey.value = null
      activeWordSentenceId.value = null
      showAllTranslations.value = false
      showAllNotes.value = false

      const last = data.progress.last_sentence_id
      if (last && data.paragraphs.some((paragraph) => paragraph.sentences.some((s) => s.id === last))) {
        activeSentenceId.value = last
        revealed.value.add(last)
      } else {
        activeSentenceId.value = null
      }
    } catch (cause) {
      article.value = null
      error.value = cause instanceof Error ? cause.message : String(cause)
    } finally {
      loading.value = false
    }
  }

  function scheduleProgressSave(lastSentenceId: string | null): void {
    if (saveTimer) clearTimeout(saveTimer)
    saveTimer = setTimeout(async () => {
      if (!article.value) return
      try {
        const saved = await api.saveProgress(article.value.id, {
          last_sentence_id: lastSentenceId,
          viewed_count: viewedIds.value.size,
          viewed_ids: [...viewedIds.value],
        })
        progress.value = saved
      } catch (cause) {
        console.error('save progress failed', cause)
      }
    }, 350)
  }

  function activateSentence(id: string, options: { reveal?: boolean; toggle?: boolean } = {}): void {
    const { reveal = true, toggle = true } = options
    if (toggle && activeSentenceId.value === id && revealed.value.has(id)) {
      revealed.value.delete(id)
      activeSentenceId.value = null
      return
    }
    activeSentenceId.value = id
    if (reveal) revealed.value.add(id)
    viewedIds.value.add(id)
    scheduleProgressSave(id)
  }

  function revealSentence(id: string): void {
    revealed.value.add(id)
    activeSentenceId.value = id
  }

  function hideSentence(id: string): void {
    revealed.value.delete(id)
  }

  function toggleAllTranslations(): void {
    showAllTranslations.value = !showAllTranslations.value
  }

  function toggleAllNotes(): void {
    showAllNotes.value = !showAllNotes.value
  }

  function activateWord(key: string, sentenceId?: string): void {
    const entry = article.value?.vocabulary.find((item) => termKey(item.term) === key)
    const targetSentence = sentenceId ?? entry?.sentenceId ?? null

    if (activeWordKey.value === key && activeWordSentenceId.value === targetSentence) {
      activeWordKey.value = null
      activeWordSentenceId.value = null
      return
    }

    activeWordKey.value = key
    activeWordSentenceId.value = targetSentence
    if (!targetSentence) return
    revealed.value.add(targetSentence)
    activeSentenceId.value = targetSentence
    viewedIds.value.add(targetSentence)
    scheduleProgressSave(targetSentence)
  }

  function closeWord(key: string): void {
    if (activeWordKey.value === key) {
      activeWordKey.value = null
      activeWordSentenceId.value = null
    }
    pinnedWords.value.delete(key)
  }

  function togglePin(key: string): void {
    if (pinnedWords.value.has(key)) pinnedWords.value.delete(key)
    else pinnedWords.value.add(key)
  }

  function isPinned(key: string): boolean {
    return pinnedWords.value.has(key)
  }

  async function setStarred(key: string, value: boolean): Promise<void> {
    const previous = vocabState.value[key] ?? defaultState(key)
    vocabState.value[key] = { ...previous, starred: value }
    try {
      vocabState.value[key] = await api.setVocabState({ term_key: key, starred: value })
    } catch (cause) {
      vocabState.value[key] = previous
      console.error('set starred failed', cause)
    }
  }

  async function setMastered(key: string, value: boolean): Promise<void> {
    const previous = vocabState.value[key] ?? defaultState(key)
    vocabState.value[key] = { ...previous, mastered: value }
    try {
      vocabState.value[key] = await api.setVocabState({ term_key: key, mastered: value })
    } catch (cause) {
      vocabState.value[key] = previous
      console.error('set mastered failed', cause)
    }
  }

  function stateFor(key: string): VocabState {
    return vocabState.value[key] ?? defaultState(key)
  }

  return {
    article,
    loading,
    error,
    activeSentenceId,
    revealed,
    showAllTranslations,
    activeWordKey,
    activeWordSentenceId,
    pinnedWords,
    showAllNotes,
    viewedIds,
    vocabState,
    score,
    progress,
    sentences,
    sentenceById,
    vocabBySentence,
    annotationsBySentence,
    viewedCount,
    progressPct,
    vocabCount,
    noteCount,
    load,
    activateSentence,
    revealSentence,
    hideSentence,
    toggleAllTranslations,
    toggleAllNotes,
    activateWord,
    closeWord,
    togglePin,
    isPinned,
    setStarred,
    setMastered,
    stateFor,
  }
})
