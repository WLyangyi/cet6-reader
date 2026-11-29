<script setup lang="ts">
import { BadgeCheck, ChevronDown, Star } from 'lucide-vue-next'
import { ref } from 'vue'
import type { VocabState, VocabularyEntry } from '../api'
import { useSettingsStore } from '../stores/settings'
import { termKey } from '../utils'
import AudioButton from './AudioButton.vue'
import ExpansionGroups from './ExpansionGroups.vue'

defineProps<{
  entries: VocabularyEntry[]
  vocabState: Record<string, VocabState>
  activeWordKey: string | null
}>()

const emit = defineEmits<{
  (event: 'select-word', key: string, sentenceId: string): void
  (event: 'toggle-star', key: string): void
  (event: 'toggle-mastered', key: string): void
}>()

const settings = useSettingsStore()
const expanded = ref<Set<string>>(new Set())

function toggleExpanded(entryId: string): void {
  if (expanded.value.has(entryId)) expanded.value.delete(entryId)
  else expanded.value.add(entryId)
}
</script>

<template>
  <table class="vocab-table">
    <thead>
      <tr>
        <th>Word / Phrase</th>
        <th>Meaning in this context</th>
        <th>Collocation / Example</th>
      </tr>
    </thead>
    <tbody>
      <template v-for="entry in entries" :key="entry.id">
        <tr class="vocab-row" :class="{ 'is-active': activeWordKey === termKey(entry.term) }">
          <td class="term-cell">
            <div class="term-line">
              <button
                type="button"
                class="term-button"
                @click="emit('select-word', termKey(entry.term), entry.sentenceId)"
              >
                {{ entry.term }}
              </button>
              <span v-if="entry.pos" class="term-pos">{{ entry.pos }}</span>
            </div>
            <div class="term-tools">
              <span v-if="entry.ipa" class="term-ipa">{{ entry.ipa }}</span>
              <AudioButton :text="entry.term" :size="13" />
              <button
                type="button"
                class="icon-btn"
                :class="{ 'is-warm': vocabState[termKey(entry.term)]?.starred }"
                aria-label="收藏"
                @click="emit('toggle-star', termKey(entry.term))"
              >
                <Star
                  :size="13"
                  :fill="vocabState[termKey(entry.term)]?.starred ? 'currentColor' : 'none'"
                />
              </button>
              <button
                type="button"
                class="icon-btn"
                :class="{ 'is-on': vocabState[termKey(entry.term)]?.mastered }"
                aria-label="标记已掌握"
                @click="emit('toggle-mastered', termKey(entry.term))"
              >
                <BadgeCheck :size="13" />
              </button>
            </div>
            <button
              v-if="entry.expansionGroups?.length"
              type="button"
              class="expand-chip"
              :class="{ 'is-open': expanded.has(entry.id) }"
              @click="toggleExpanded(entry.id)"
            >
              + 扩展 {{ entry.expansionGroups.length }}
              <ChevronDown :size="12" />
            </button>
          </td>

          <td class="meaning-cell">
            <p class="meaning-en">{{ entry.meaningInContext }}</p>
            <p v-if="settings.zhHints && entry.zhHint" class="meaning-zh">{{ entry.zhHint }}</p>
            <p v-if="entry.note" class="meaning-note">{{ entry.note }}</p>
          </td>

          <td class="example-cell">
            <p v-if="entry.collocation" class="collocation">{{ entry.collocation }}</p>
            <p v-if="entry.example" class="example">{{ entry.example }}</p>
          </td>
        </tr>

        <tr v-if="expanded.has(entry.id)" class="expansion-row">
          <td colspan="3">
            <ExpansionGroups v-if="entry.expansionGroups?.length" :groups="entry.expansionGroups" />
          </td>
        </tr>
      </template>
    </tbody>
  </table>
</template>

<style scoped>
.vocab-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 13px;
}

.vocab-table th {
  padding: 10px 14px;
  border-bottom: 1px solid var(--line);
  color: var(--muted);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-align: left;
  text-transform: uppercase;
}

.vocab-table td {
  padding: 13px 14px;
  border-bottom: 1px solid rgba(148, 180, 216, 0.08);
  vertical-align: top;
}

.vocab-row {
  transition: background 0.18s ease;
}

.vocab-row:hover,
.vocab-row.is-active {
  background: rgba(62, 224, 198, 0.035);
}

.term-cell {
  width: 25%;
}

.term-line {
  display: flex;
  align-items: baseline;
  gap: 7px;
}

.term-button {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--accent);
  font-family: var(--font-display);
  font-size: 16px;
  font-weight: 600;
  text-align: left;
  transition: color 0.18s ease, text-shadow 0.18s ease;
}

.term-button:hover {
  color: #b9fff5;
  text-shadow: 0 0 18px rgba(62, 224, 198, 0.35);
}

.term-pos {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--muted);
}

.term-tools {
  display: flex;
  align-items: center;
  gap: 2px;
  margin-top: 3px;
}

.term-ipa {
  margin-right: 2px;
  font-family: var(--font-mono);
  font-size: 10.5px;
  color: var(--muted);
}

.expand-chip {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  margin-top: 7px;
  padding: 3px 8px;
  border: 1px solid rgba(62, 224, 198, 0.22);
  border-radius: 999px;
  background: rgba(62, 224, 198, 0.07);
  color: var(--accent);
  font-size: 10.5px;
  transition: background 0.18s ease, border-color 0.18s ease;
}

.expand-chip:hover,
.expand-chip.is-open {
  background: rgba(62, 224, 198, 0.14);
  border-color: rgba(62, 224, 198, 0.4);
}

.expand-chip svg {
  transition: transform 0.2s ease;
}

.expand-chip.is-open svg {
  transform: rotate(180deg);
}

.meaning-en {
  margin: 0;
  color: var(--text);
  font-size: 12.5px;
  line-height: 1.6;
}

.meaning-zh {
  margin: 4px 0 0;
  color: var(--muted);
  font-size: 11px;
}

.meaning-note {
  margin: 6px 0 0;
  color: var(--warm);
  font-size: 11px;
  line-height: 1.6;
}

.collocation {
  margin: 0;
  color: var(--text-2);
  font-size: 12px;
  line-height: 1.55;
}

.example {
  margin: 5px 0 0;
  padding-left: 9px;
  border-left: 1px solid rgba(148, 180, 216, 0.18);
  color: var(--muted);
  font-size: 11.5px;
  font-style: italic;
  line-height: 1.55;
}

.expansion-row td {
  padding: 0 14px 16px;
  background: rgba(7, 13, 23, 0.22);
}

@media (max-width: 860px) {
  .vocab-table,
  .vocab-table tbody,
  .vocab-table tr,
  .vocab-table td {
    display: block;
    width: 100%;
  }

  .vocab-table thead {
    display: none;
  }

  .vocab-row {
    margin-bottom: 10px;
    padding: 12px;
    border: 1px solid var(--line);
    border-radius: 12px;
  }

  .vocab-table td {
    padding: 0 0 10px;
    border-bottom: 0;
  }

  .vocab-table td:last-child {
    padding-bottom: 0;
  }

  .term-cell,
  .meaning-cell,
  .example-cell {
    width: 100%;
  }
}
</style>
