<script setup lang="ts">
import type { ExpansionGroup } from '../api'
import { useSettingsStore } from '../stores/settings'
import { kindLabel } from '../utils'
import AudioButton from './AudioButton.vue'

defineProps<{ groups: ExpansionGroup[] }>()

const settings = useSettingsStore()
</script>

<template>
  <div class="expansion-groups">
    <section
      v-for="group in groups"
      :key="`${group.kind}-${group.title}`"
      class="expansion-group"
      :class="`kind-${group.kind}`"
    >
      <header class="expansion-group__head">
        <span class="expansion-kind">{{ kindLabel(group.kind) }}</span>
        <span class="expansion-title">{{ group.title }}</span>
      </header>

      <div class="expansion-items">
        <div v-for="item in group.items" :key="item.term" class="expansion-item">
          <div class="expansion-term-row">
            <span class="expansion-term">{{ item.term }}</span>
            <span v-if="item.pos" class="expansion-pos">{{ item.pos }}</span>
            <AudioButton :text="item.term" :size="12" />
          </div>
          <p class="expansion-meaning">{{ item.meaningEn }}</p>
          <p v-if="settings.zhHints && item.zhHint" class="expansion-zh">{{ item.zhHint }}</p>
          <p v-if="item.note" class="expansion-note">{{ item.note }}</p>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.expansion-groups {
  margin-top: 10px;
}

.expansion-group {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid rgba(148, 180, 216, 0.1);
}

.expansion-group__head {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.expansion-kind {
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
}

.kind-theme .expansion-kind,
.kind-collocation .expansion-kind {
  color: var(--accent-2);
}

.kind-root .expansion-kind,
.kind-contrast .expansion-kind {
  color: var(--warm);
}

.kind-confusable .expansion-kind,
.kind-antonym .expansion-kind {
  color: var(--danger);
}

.kind-synonym .expansion-kind {
  color: var(--violet);
}

.expansion-title {
  font-size: 11.5px;
  color: var(--text-2);
}

.expansion-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 8px;
}

.expansion-item {
  padding: 8px 10px;
  border-radius: 10px;
  border: 1px solid rgba(148, 180, 216, 0.08);
  background: rgba(7, 13, 23, 0.28);
}

.expansion-term-row {
  display: flex;
  align-items: center;
  gap: 7px;
}

.expansion-term {
  font-size: 12.5px;
  font-weight: 650;
  color: var(--text);
}

.expansion-pos {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--muted);
}

.expansion-meaning {
  margin: 4px 0 0;
  font-size: 12px;
  line-height: 1.55;
  color: var(--text-2);
}

.expansion-zh {
  margin: 3px 0 0;
  font-size: 11px;
  color: var(--muted);
}

.expansion-note {
  margin: 6px 0 0;
  font-size: 11px;
  line-height: 1.6;
  color: var(--warm);
}
</style>
