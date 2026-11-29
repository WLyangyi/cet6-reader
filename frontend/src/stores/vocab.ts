import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { api, type AggregatedVocab } from '../api'

export type VocabFilter = 'all' | 'starred' | 'unmastered' | 'mastered'

export const useVocabStore = defineStore('vocab', () => {
  const items = ref<AggregatedVocab[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)
  const query = ref('')
  const filter = ref<VocabFilter>('all')

  const filtered = computed(() => {
    const keyword = query.value.trim().toLowerCase()
    return items.value.filter((item) => {
      if (filter.value === 'starred' && !item.state.starred) return false
      if (filter.value === 'mastered' && !item.state.mastered) return false
      if (filter.value === 'unmastered' && item.state.mastered) return false
      if (!keyword) return true
      const haystack = [
        item.term,
        item.ipa ?? '',
        ...item.sources.flatMap((source) => [
          source.meaning_in_context,
          source.zh_hint ?? '',
          source.note ?? '',
        ]),
      ]
        .join(' ')
        .toLowerCase()
      return haystack.includes(keyword)
    })
  })

  const stats = computed(() => ({
    total: items.value.length,
    mastered: items.value.filter((item) => item.state.mastered).length,
    starred: items.value.filter((item) => item.state.starred).length,
  }))

  async function load(force = false): Promise<void> {
    if (items.value.length > 0 && !force) return
    loading.value = true
    error.value = null
    try {
      const data = await api.listVocab()
      items.value = data.items
    } catch (cause) {
      error.value = cause instanceof Error ? cause.message : String(cause)
    } finally {
      loading.value = false
    }
  }

  async function setStarred(key: string, value: boolean): Promise<void> {
    const item = items.value.find((entry) => entry.term_key === key)
    if (!item) return
    const previous = { ...item.state }
    item.state = { ...item.state, starred: value }
    try {
      item.state = await api.setVocabState({ term_key: key, starred: value })
    } catch (cause) {
      item.state = previous
      console.error('set starred failed', cause)
    }
  }

  async function setMastered(key: string, value: boolean): Promise<void> {
    const item = items.value.find((entry) => entry.term_key === key)
    if (!item) return
    const previous = { ...item.state }
    item.state = { ...item.state, mastered: value }
    try {
      item.state = await api.setVocabState({ term_key: key, mastered: value })
    } catch (cause) {
      item.state = previous
      console.error('set mastered failed', cause)
    }
  }

  return { items, loading, error, query, filter, filtered, stats, load, setStarred, setMastered }
})
