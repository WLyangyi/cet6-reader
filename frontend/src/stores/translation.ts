import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import {
  api,
  type TranslationTopic,
  type TranslationWordCard,
  type VocabState,
} from '../api'
import { termKey } from '../utils'

export const useTranslationStore = defineStore('translation', () => {
  const topic = ref<TranslationTopic | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const revealed = ref<Set<string>>(new Set())
  const activeExampleId = ref<string | null>(null)
  const activeWordKey = ref<string | null>(null)
  const activeWordExampleId = ref<string | null>(null)
  const showAll = ref(false)
  const vocabState = ref<Record<string, VocabState>>({})

  const cardByKey = computed<Record<string, TranslationWordCard>>(() => {
    const map: Record<string, TranslationWordCard> = {}
    for (const example of topic.value?.examples ?? []) {
      for (const sentence of example.sentences) {
        for (const card of sentence.wordCards) {
          map[termKey(card.term)] = card
        }
      }
    }
    return map
  })

  const activeCard = computed(() =>
    activeWordKey.value ? cardByKey.value[activeWordKey.value] ?? null : null,
  )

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
      const data = await api.getTranslationTopic(id)
      topic.value = data.topic
      vocabState.value = data.vocabState ?? {}
      revealed.value = new Set()
      activeExampleId.value = null
      activeWordKey.value = null
      activeWordExampleId.value = null
      showAll.value = false
    } catch (cause) {
      topic.value = null
      error.value = cause instanceof Error ? cause.message : String(cause)
    } finally {
      loading.value = false
    }
  }

  function isRevealed(exampleId: string): boolean {
    return showAll.value || revealed.value.has(exampleId)
  }

  /** 点题展开译文；再点一次把译文和词卡一起收回。 */
  function toggleExample(exampleId: string): void {
    if (isRevealed(exampleId) && activeExampleId.value === exampleId && !showAll.value) {
      revealed.value.delete(exampleId)
      activeExampleId.value = null
      activeWordKey.value = null
      activeWordExampleId.value = null
      return
    }
    revealed.value.add(exampleId)
    activeExampleId.value = exampleId
    activeWordKey.value = null
    activeWordExampleId.value = null
  }

  function revealExample(exampleId: string): void {
    revealed.value.add(exampleId)
    activeExampleId.value = exampleId
  }

  function toggleWord(key: string, exampleId: string): void {
    if (activeWordKey.value === key && activeWordExampleId.value === exampleId) {
      activeWordKey.value = null
      activeWordExampleId.value = null
      return
    }
    revealed.value.add(exampleId)
    activeExampleId.value = exampleId
    activeWordKey.value = key
    activeWordExampleId.value = exampleId
  }

  function closeWord(): void {
    activeWordKey.value = null
    activeWordExampleId.value = null
  }

  function toggleAll(): void {
    showAll.value = !showAll.value
    if (!showAll.value) closeWord()
  }

  function stateFor(key: string): VocabState {
    return vocabState.value[key] ?? defaultState(key)
  }

  async function setStarred(key: string, value: boolean): Promise<void> {
    const previous = stateFor(key)
    vocabState.value[key] = { ...previous, starred: value }
    try {
      vocabState.value[key] = await api.setVocabState({ term_key: key, starred: value })
    } catch (cause) {
      vocabState.value[key] = previous
      console.error('set starred failed', cause)
    }
  }

  async function setMastered(key: string, value: boolean): Promise<void> {
    const previous = stateFor(key)
    vocabState.value[key] = { ...previous, mastered: value }
    try {
      vocabState.value[key] = await api.setVocabState({ term_key: key, mastered: value })
    } catch (cause) {
      vocabState.value[key] = previous
      console.error('set mastered failed', cause)
    }
  }

  return {
    topic,
    loading,
    error,
    revealed,
    activeExampleId,
    activeWordKey,
    activeWordExampleId,
    showAll,
    vocabState,
    cardByKey,
    activeCard,
    load,
    isRevealed,
    toggleExample,
    revealExample,
    toggleWord,
    closeWord,
    toggleAll,
    stateFor,
    setStarred,
    setMastered,
  }
})
