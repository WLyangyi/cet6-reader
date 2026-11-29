<script setup lang="ts">
import { MousePointer2 } from 'lucide-vue-next'
import { computed } from 'vue'
import type { Annotation, Sentence, VocabularyEntry } from '../api'

const props = withDefaults(
  defineProps<{
    sentence: Sentence | null
    annotations: Annotation[]
    word: VocabularyEntry | null
    sentenceIndex: number | null
  }>(),
  { sentence: null, word: null, sentenceIndex: null },
)

const emit = defineEmits<{ (event: 'focus'): void }>()

const isWord = computed(() => Boolean(props.word))
const hasContent = computed(() => Boolean(props.word || props.annotations.length > 0))
</script>

<template>
  <aside class="hover-summary" :class="{ 'has-content': hasContent, 'is-word': isWord }">
    <template v-if="hasContent">
      <div class="summary-left">
        <span class="summary-label"><MousePointer2 :size="12" /> 悬停笔记</span>
        <span v-if="isWord" class="summary-kind is-word">词汇</span>
        <span v-else class="summary-kind">句子</span>
      </div>

      <div class="summary-main">
        <div class="summary-title-row">
          <strong class="summary-title">
            {{ word ? word.term : `第 ${sentenceIndex} 句` }}
          </strong>
          <span v-if="word && word.pos" class="summary-pos">{{ word.pos }}</span>
          <span v-else-if="!word" class="summary-count">{{ annotations.length }} 条笔记</span>
        </div>
        <p class="summary-text">
          {{ word ? word.meaningInContext : annotations[0]?.title }}
        </p>
      </div>

      <button type="button" class="summary-action" @click="emit('focus')">
        {{ word ? '打开' : '展开' }}
      </button>
    </template>

    <p v-else class="summary-empty">把鼠标移到句子或青色词上，这里会显示对应笔记。</p>
  </aside>
</template>

<style scoped>
.hover-summary {
  position: relative;
  z-index: 20;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  align-items: center;
  gap: 12px;
  height: 84px;
  padding: 9px 13px;
  border: 1px solid rgba(246, 180, 92, 0.18);
  border-radius: 12px;
  background: linear-gradient(180deg, rgba(16, 29, 48, 0.96), rgba(12, 21, 36, 0.94));
  box-shadow: 0 12px 36px rgba(0, 0, 0, 0.32);
  backdrop-filter: blur(16px);
  pointer-events: none;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}

.hover-summary.has-content {
  border-color: rgba(246, 180, 92, 0.42);
  box-shadow: 0 0 0 1px rgba(246, 180, 92, 0.08), 0 16px 40px rgba(0, 0, 0, 0.38);
}

.hover-summary.is-word.has-content {
  border-color: rgba(62, 224, 198, 0.48);
  box-shadow: 0 0 0 1px rgba(62, 224, 198, 0.1), 0 16px 40px rgba(0, 0, 0, 0.38);
}

.summary-left {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 3px;
}

.summary-label {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--warm);
  font-size: 8.5px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  white-space: nowrap;
}

.is-word .summary-label {
  color: var(--accent);
}

.summary-kind {
  padding: 1px 7px;
  border: 1px solid rgba(246, 180, 92, 0.22);
  border-radius: 999px;
  color: var(--warm);
  font-size: 8.5px;
  line-height: 1.5;
}

.summary-kind.is-word {
  border-color: rgba(62, 224, 198, 0.24);
  color: var(--accent);
}

.summary-main {
  min-width: 0;
}

.summary-title-row {
  display: flex;
  align-items: baseline;
  gap: 6px;
  min-width: 0;
}

.summary-title {
  overflow: hidden;
  color: var(--text);
  font-family: var(--font-display);
  font-size: 14px;
  font-weight: 600;
  line-height: 1.2;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.summary-pos {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 9px;
  white-space: nowrap;
}

.summary-count {
  color: var(--muted);
  font-size: 9px;
  white-space: nowrap;
}

.summary-text {
  margin: 3px 0 0;
  display: -webkit-box;
  overflow: hidden;
  color: var(--text-2);
  font-size: 11px;
  line-height: 1.45;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.summary-action {
  padding: 6px 10px;
  border: 1px solid rgba(62, 224, 198, 0.24);
  border-radius: 999px;
  background: rgba(62, 224, 198, 0.08);
  color: var(--accent);
  font-size: 10.5px;
  font-weight: 600;
  pointer-events: auto;
  transition: background 0.18s ease, border-color 0.18s ease;
}

.summary-action:hover {
  border-color: rgba(62, 224, 198, 0.45);
  background: rgba(62, 224, 198, 0.16);
}

.summary-empty {
  grid-column: 1 / -1;
  margin: 0;
  color: var(--muted);
  font-size: 11.5px;
  line-height: 1.6;
}

@media (max-width: 900px) {
  .hover-summary {
    display: none;
  }
}
</style>
