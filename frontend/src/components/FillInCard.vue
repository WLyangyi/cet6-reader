<script setup lang="ts">
import { Check, MapPin, X } from 'lucide-vue-next'
import { computed } from 'vue'
import type { FillIn } from '../api'

const props = defineProps<{
  question: FillIn
  index: number
  value: string
  locked: boolean
  correct: boolean | null
}>()

const emit = defineEmits<{
  (event: 'update:value', value: string): void
  (event: 'check'): void
  (event: 'focus'): void
  (event: 'locate', sentenceId: string): void
}>()

const parts = computed(() => props.question.prompt.split(/_{3,}/))

function onInput(event: Event): void {
  emit('update:value', (event.target as HTMLInputElement).value)
}

function check(): void {
  if (!props.locked && props.value.trim()) emit('check')
}
</script>

<template>
  <article
    class="question-card"
    :class="{ 'is-correct': locked && correct, 'is-wrong': locked && correct === false }"
  >
    <header class="question-head">
      <span class="q-index">{{ String(index).padStart(2, '0') }}</span>
      <div class="q-body">
        <p class="q-prompt">
          <span>{{ parts[0] }}</span><span class="blank">______</span><span>{{ parts[1] ?? '' }}</span>
        </p>

        <div class="fill-row">
          <input
            class="field fill-input"
            :value="value"
            :disabled="locked"
            placeholder="输入答案"
            autocomplete="off"
            spellcheck="false"
            @input="onInput"
            @focus="emit('focus')"
            @keydown.enter="check"
          />
          <button
            type="button"
            class="btn btn-primary btn-sm"
            :disabled="locked || !value.trim()"
            @click="check"
          >
            检查
          </button>
        </div>
      </div>
    </header>

    <div v-if="locked" class="answer-feedback">
      <div class="feedback-head">
        <span class="feedback-verdict" :class="correct ? 'ok' : 'bad'">
          <Check v-if="correct" :size="13" />
          <X v-else :size="13" />
          {{ correct ? '正确' : '错误' }}
        </span>
        <span class="feedback-answer">答案：{{ question.answer }}</span>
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

.q-prompt {
  margin: 0;
  color: var(--text);
  font-size: 14px;
  line-height: 1.75;
}

.blank {
  display: inline-block;
  min-width: 58px;
  margin: 0 3px;
  border-bottom: 1.5px solid rgba(62, 224, 198, 0.5);
  color: var(--accent);
  font-family: var(--font-mono);
  text-align: center;
  letter-spacing: 3px;
}

.fill-row {
  display: flex;
  gap: 8px;
  margin-top: 11px;
}

.fill-input {
  max-width: 260px;
  padding: 9px 12px;
  font-size: 13px;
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
  .fill-row {
    flex-direction: column;
  }

  .fill-input {
    max-width: none;
  }
}
</style>
