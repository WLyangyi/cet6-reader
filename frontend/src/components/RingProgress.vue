<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    value: number
    size?: number
    stroke?: number
    color?: string
    track?: string
    label?: string
  }>(),
  {
    size: 56,
    stroke: 5,
    color: 'var(--accent)',
    track: 'rgba(148,180,216,.14)',
    label: '',
  },
)

const radius = computed(() => (props.size - props.stroke) / 2)
const circumference = computed(() => 2 * Math.PI * radius.value)
const clamped = computed(() => Math.min(100, Math.max(0, props.value)))
const dash = computed(
  () => `${(clamped.value / 100) * circumference.value} ${circumference.value}`,
)
const center = computed(() => props.size / 2)
</script>

<template>
  <svg
    class="ring-progress"
    :width="size"
    :height="size"
    :viewBox="`0 0 ${size} ${size}`"
    role="img"
    :aria-label="`${clamped}%`"
  >
    <circle
      :cx="center"
      :cy="center"
      :r="radius"
      fill="none"
      :stroke="track"
      :stroke-width="stroke"
    />
    <circle
      :cx="center"
      :cy="center"
      :r="radius"
      fill="none"
      :stroke="color"
      :stroke-width="stroke"
      stroke-linecap="round"
      :stroke-dasharray="dash"
      :transform="`rotate(-90 ${center} ${center})`"
      class="ring-progress__value"
    />
    <text
      v-if="label"
      :x="center"
      :y="center"
      text-anchor="middle"
      dominant-baseline="central"
      class="ring-progress__label"
    >
      {{ label }}
    </text>
  </svg>
</template>

<style scoped>
.ring-progress {
  display: block;
  flex: 0 0 auto;
}

.ring-progress__value {
  transition: stroke-dasharray 0.5s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.ring-progress__label {
  fill: var(--text);
  font-family: var(--font-body);
  font-size: 10.5px;
  font-weight: 650;
}
</style>
