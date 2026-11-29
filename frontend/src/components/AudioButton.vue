<script setup lang="ts">
import { Volume2 } from 'lucide-vue-next'
import { useSpeech } from '../composables/useSpeech'

withDefaults(
  defineProps<{
    text: string
    size?: number
    label?: string
  }>(),
  { size: 15, label: '' },
)

const { speak, speaking } = useSpeech()
</script>

<template>
  <button
    type="button"
    class="audio-btn"
    :class="{ 'is-speaking': speaking }"
    :title="label || `朗读：${text}`"
    :aria-label="label || `朗读 ${text}`"
    @click.stop="speak(text)"
  >
    <Volume2 :size="size" />
  </button>
</template>

<style scoped>
.audio-btn {
  display: inline-grid;
  place-items: center;
  width: 26px;
  height: 26px;
  padding: 0;
  border-radius: 8px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  transition: color 0.18s ease, background 0.18s ease, border-color 0.18s ease;
}

.audio-btn:hover {
  color: var(--accent);
  background: var(--accent-soft);
  border-color: rgba(62, 224, 198, 0.24);
}

.audio-btn.is-speaking {
  color: var(--accent);
  animation: audio-pulse 1s ease-in-out infinite;
}

@keyframes audio-pulse {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.45;
  }
}
</style>
