<script setup lang="ts">
import { Languages, X } from 'lucide-vue-next'
import type { Sentence } from '../api'
import AudioButton from './AudioButton.vue'

withDefaults(
  defineProps<{
    sentence: Sentence
    closable?: boolean
  }>(),
  { closable: true },
)

const emit = defineEmits<{ (event: 'close'): void }>()
</script>

<template>
  <div class="inline-translation">
    <div class="inline-head">
      <span class="inline-label"><Languages :size="12" /> 译文</span>
      <div class="inline-actions">
        <AudioButton :text="sentence.text" :size="13" />
        <button
          v-if="closable"
          type="button"
          class="icon-btn"
          aria-label="收起译文"
          @click="emit('close')"
        >
          <X :size="13" />
        </button>
      </div>
    </div>
    <p class="inline-text">{{ sentence.translation }}</p>
  </div>
</template>

<style scoped>
.inline-translation {
  display: block;
  width: 100%;
  margin: 8px 0 16px;
  padding: 9px 13px 10px;
  border-left: 2px solid rgba(122, 162, 255, 0.55);
  border-radius: 0 10px 10px 0;
  background: linear-gradient(
    90deg,
    rgba(122, 162, 255, 0.07),
    rgba(122, 162, 255, 0.025)
  );
}

.inline-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.inline-label {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--accent-2);
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.inline-actions {
  display: flex;
  align-items: center;
  gap: 1px;
}

.inline-text {
  margin: 4px 0 0;
  color: var(--text-2);
  font-size: 13px;
  line-height: 1.78;
}
</style>
