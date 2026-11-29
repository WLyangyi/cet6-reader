<script setup lang="ts">
import { Check, MapPin, X } from 'lucide-vue-next'
import { computed } from 'vue'
import type { ReadingCheck } from '../api'

const props = defineProps<{
  question: ReadingCheck
  index: number
  selected: boolean | null
}>()

const emit = defineEmits<{
  (event: 'answer', value: boolean): void
  (event: 'locate', sentenceId: string): void
}>()

const locked = computed(() => props.selected !== null)
const isCorrect = computed(() => props.selected === props.question.answer)

function choose(value: boolean): void {
  if (locked.value) return
  emit('answer', value)
}
</script>

<template>
  <article
    class="question-card"
    :class="{ 'is-correct': locked && isCorrect, 'is-wrong': locked && !isCorrect }"
  >
    <header class="question-head">
      <span class="q-index">{{ String(index).padStart(2, '0') }}</span>
      <p class="q-statement">{{ question.statement }}</p>
    </header>

    <div class="tf-actions">
      <button
        type="button"
        class="tf-btn"
        :class="{
          'is-selected': selected === true,
          'is-answer': locked && question.answer === true,
          'is-wrong': locked && selected === true && !isCorrect,
        }"
        :disabled="locked"
        @click="choose(true)"
      >
        True
      </button>
      <button
        type="button"
        class="tf-btn"
        :class="{
          'is-selected': selected === false,
          'is-answer': locked && question.answer === false,
          'is-wrong': locked && selected === false && !isCorrect,
        }"
        :disabled="locked"
        @click="choose(false)"
      >
        False
      </button>
    </div>

    <div v-if="locked" class="answer-feedback">
      <div class="feedback-head">
        <span class="feedback-verdict" :class="isCorrect ? 'ok' : 'bad'">
          <Check v-if="isCorrect" :size="13" />
          <X v-else :size="13" />
          {{ isCorrect ? '正确' : '错误' }}
        </span>
        <span class="feedback-answer">答案：{{ question.answer ? 'True' : 'False' }}</span>
      </div>
      <p class="feedback-text">{{ question.explanation }}</p>
      <button
        type="button"
        class="btn btn-sm locate-btn"
        @click="emit('locate', question.evidenceSentenceId)"
      >
        <MapPin :size="13" /> 定位原文
      </button>
    </div>
  </article>
</template>

<style scoped>
.question-card {
  padding: 16px 18px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: rgba(16, 29, 48, 0.55);
  transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}

.question-card.is-correct {
  border-color: rgba(62, 224, 198, 0.32);
  box-shadow: inset 3px 0 0 rgba(62, 224, 198, 0.6);
}

.question-card.is-wrong {
  border-color: rgba(255, 122, 138, 0.3);
  box-shadow: inset 3px 0 0 rgba(255, 122, 138, 0.6);
}

.question-head {
  display: grid;
  grid-template-columns: 34px 1fr;
  gap: 10px;
  align-items: start;
}

.q-index {
  display: inline-grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: 9px;
  border: 1px solid var(--line);
  background: rgba(148, 180, 216, 0.05);
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 10.5px;
}

.q-statement {
  margin: 0;
  color: var(--text);
  font-size: 14px;
  line-height: 1.7;
}

.tf-actions {
  display: flex;
  gap: 8px;
  margin-top: 13px;
  padding-left: 44px;
}

.tf-btn {
  min-width: 78px;
  padding: 8px 16px;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  background: rgba(148, 180, 216, 0.05);
  color: var(--text-2);
  font-size: 12.5px;
  font-weight: 600;
  transition: background 0.18s ease, color 0.18s ease, border-color 0.18s ease;
}

.tf-btn:hover:not(:disabled) {
  color: var(--text);
  background: rgba(148, 180, 216, 0.1);
}

.tf-btn.is-selected {
  color: var(--text);
  border-color: rgba(122, 162, 255, 0.45);
  background: rgba(122, 162, 255, 0.12);
}

.tf-btn.is-answer {
  color: var(--accent);
  border-color: rgba(62, 224, 198, 0.45);
  background: rgba(62, 224, 198, 0.11);
}

.tf-btn.is-wrong {
  color: var(--danger);
  border-color: rgba(255, 122, 138, 0.45);
  background: rgba(255, 122, 138, 0.1);
}

.tf-btn:disabled {
  cursor: default;
  opacity: 0.85;
}

.answer-feedback {
  margin-top: 13px;
  padding: 12px 13px;
  border-radius: 11px;
  border: 1px solid rgba(148, 180, 216, 0.12);
  background: rgba(7, 13, 23, 0.3);
}

.feedback-head {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.feedback-verdict {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  font-weight: 700;
}

.feedback-verdict.ok {
  color: var(--accent);
}

.feedback-verdict.bad {
  color: var(--danger);
}

.feedback-answer {
  color: var(--text-2);
  font-size: 11.5px;
}

.feedback-text {
  margin: 7px 0 0;
  color: var(--text-2);
  font-size: 12.5px;
  line-height: 1.7;
}

.locate-btn {
  margin-top: 9px;
}

@media (max-width: 560px) {
  .tf-actions {
    padding-left: 0;
  }
}
</style>
