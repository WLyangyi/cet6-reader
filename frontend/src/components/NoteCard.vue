<script setup lang="ts">
import { ChevronDown } from 'lucide-vue-next'
import type { Annotation } from '../api'
import { annotationKindLabel } from '../utils'

withDefaults(
  defineProps<{
    annotation: Annotation
    collapsed?: boolean
    highlighted?: boolean
  }>(),
  { collapsed: false, highlighted: false },
)

const emit = defineEmits<{ (event: 'expand'): void }>()
</script>

<template>
  <article
    class="note-card"
    :class="{ 'is-collapsed': collapsed, 'is-highlighted': highlighted }"
    @click="collapsed && emit('expand')"
  >
    <header class="note-card__head">
      <span class="note-kind">{{ annotationKindLabel(annotation.kind) }}</span>
      <button
        v-if="collapsed"
        type="button"
        class="collapse-btn"
        aria-label="展开笔记"
        @click.stop="emit('expand')"
      >
        <ChevronDown :size="13" />
      </button>
    </header>

    <template v-if="collapsed">
      <p class="note-collapsed-title">{{ annotation.title }}</p>
    </template>
    <template v-else>
      <h4 class="note-title">{{ annotation.title }}</h4>
      <p class="note-body">{{ annotation.body }}</p>
      <p v-if="annotation.example" class="note-example">{{ annotation.example }}</p>
    </template>
  </article>
</template>

<style scoped>
.note-card {
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px solid rgba(246, 180, 92, 0.18);
  border-left: 2px solid rgba(246, 180, 92, 0.65);
  background: linear-gradient(180deg, rgba(246, 180, 92, 0.08), rgba(246, 180, 92, 0.03));
  transition: border-color 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
}

.note-card.is-collapsed {
  padding: 9px 12px;
  cursor: pointer;
}

.note-card.is-collapsed:hover {
  border-color: rgba(246, 180, 92, 0.42);
}

.note-card.is-highlighted {
  border-color: rgba(246, 180, 92, 0.78);
  box-shadow: 0 0 0 1px rgba(246, 180, 92, 0.25), 0 0 26px rgba(246, 180, 92, 0.14);
  background: linear-gradient(180deg, rgba(246, 180, 92, 0.13), rgba(246, 180, 92, 0.05));
}

.note-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.note-kind {
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--warm);
}

.collapse-btn {
  display: inline-grid;
  place-items: center;
  width: 22px;
  height: 22px;
  padding: 0;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--warm);
  transition: background 0.18s ease;
}

.collapse-btn:hover {
  background: rgba(246, 180, 92, 0.14);
}

.note-collapsed-title {
  margin: 4px 0 0;
  display: -webkit-box;
  overflow: hidden;
  color: var(--text);
  font-family: var(--font-display);
  font-size: 12.5px;
  line-height: 1.38;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.note-title {
  margin: 5px 0 0;
  font-family: var(--font-display);
  font-size: 14px;
  font-weight: 600;
  line-height: 1.35;
  color: var(--text);
}

.note-body {
  margin: 6px 0 0;
  font-size: 12.5px;
  line-height: 1.65;
  color: var(--text-2);
  white-space: pre-line;
}

.note-example {
  margin: 8px 0 0;
  padding-left: 10px;
  border-left: 1px solid rgba(246, 180, 92, 0.35);
  font-size: 11.5px;
  line-height: 1.6;
  font-style: italic;
  color: var(--text-2);
}
</style>
