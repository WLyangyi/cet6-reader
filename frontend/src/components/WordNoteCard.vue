<script setup lang="ts">
import { BadgeCheck, ChevronDown, Pin, Star, X } from 'lucide-vue-next'
import type { VocabState, VocabularyEntry } from '../api'
import { useSettingsStore } from '../stores/settings'
import AudioButton from './AudioButton.vue'
import ExpansionGroups from './ExpansionGroups.vue'

withDefaults(
  defineProps<{
    entry: VocabularyEntry
    state: VocabState
    pinned: boolean
    collapsed?: boolean
    highlighted?: boolean
  }>(),
  { collapsed: false, highlighted: false },
)

const emit = defineEmits<{
  (event: 'close'): void
  (event: 'toggle-pin'): void
  (event: 'toggle-star'): void
  (event: 'toggle-mastered'): void
  (event: 'expand'): void
}>()

const settings = useSettingsStore()
</script>

<template>
  <article
    class="word-card"
    :class="{ 'is-collapsed': collapsed, 'is-highlighted': highlighted }"
    @click="collapsed && emit('expand')"
  >
    <header class="word-card__head">
      <div class="word-title-row">
        <span class="word-term">{{ entry.term }}</span>
        <span v-if="entry.pos" class="word-pos">{{ entry.pos }}</span>
        <span v-if="!collapsed && entry.ipa" class="word-ipa">{{ entry.ipa }}</span>
        <AudioButton v-if="!collapsed" :text="entry.term" :size="14" />
      </div>

      <div class="word-actions">
        <button
          v-if="collapsed"
          type="button"
          class="collapse-btn"
          aria-label="展开词汇笔记"
          @click.stop="emit('expand')"
        >
          <ChevronDown :size="13" />
        </button>
        <template v-else>
          <button
            type="button"
            class="icon-btn"
            :class="{ 'is-warm': pinned }"
            :aria-label="pinned ? '取消钉住' : '钉住笔记'"
            :title="pinned ? '取消钉住' : '钉住笔记'"
            @click="emit('toggle-pin')"
          >
            <Pin :size="13" :fill="pinned ? 'currentColor' : 'none'" />
          </button>
          <button
            type="button"
            class="icon-btn"
            :class="{ 'is-warm': state.starred }"
            :aria-label="state.starred ? '取消收藏' : '收藏'"
            @click="emit('toggle-star')"
          >
            <Star :size="13" :fill="state.starred ? 'currentColor' : 'none'" />
          </button>
          <button
            type="button"
            class="icon-btn"
            :class="{ 'is-on': state.mastered }"
            :aria-label="state.mastered ? '标记为未掌握' : '标记为已掌握'"
            @click="emit('toggle-mastered')"
          >
            <BadgeCheck :size="13" />
          </button>
          <button type="button" class="icon-btn" aria-label="关闭笔记" @click="emit('close')">
            <X :size="14" />
          </button>
        </template>
      </div>
    </header>

    <template v-if="collapsed">
      <p class="word-collapsed-meaning">{{ entry.meaningInContext }}</p>
    </template>
    <template v-else>
      <p class="word-meaning">{{ entry.meaningInContext }}</p>
      <p v-if="settings.zhHints && entry.zhHint" class="word-zh">{{ entry.zhHint }}</p>
      <p v-if="entry.note" class="word-note">{{ entry.note }}</p>

      <p v-if="entry.collocation" class="word-line">
        <span class="word-line__label">搭配</span>
        <span>{{ entry.collocation }}</span>
      </p>
      <p v-if="entry.example" class="word-example">{{ entry.example }}</p>

      <ExpansionGroups v-if="entry.expansionGroups?.length" :groups="entry.expansionGroups" />
    </template>
  </article>
</template>

<style scoped>
.word-card {
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px solid rgba(62, 224, 198, 0.18);
  border-left: 2px solid rgba(62, 224, 198, 0.62);
  background: linear-gradient(180deg, rgba(62, 224, 198, 0.07), rgba(62, 224, 198, 0.02));
  transition: border-color 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
}

.word-card.is-collapsed {
  padding: 9px 12px;
  cursor: pointer;
}

.word-card.is-collapsed:hover {
  border-color: rgba(62, 224, 198, 0.42);
}

.word-card.is-highlighted {
  border-color: rgba(62, 224, 198, 0.8);
  box-shadow: 0 0 0 1px rgba(62, 224, 198, 0.25), 0 0 26px rgba(62, 224, 198, 0.14);
  background: linear-gradient(180deg, rgba(62, 224, 198, 0.12), rgba(62, 224, 198, 0.04));
}

.is-collapsed .word-term {
  font-size: 15px;
}

.word-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.word-title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  min-width: 0;
}

.word-term {
  font-family: var(--font-display);
  font-size: 16px;
  font-weight: 600;
  line-height: 1.2;
  color: var(--text);
}

.word-pos {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--muted);
}

.word-ipa {
  font-family: var(--font-mono);
  font-size: 10.5px;
  color: var(--muted);
}

.word-actions {
  display: flex;
  align-items: center;
  gap: 1px;
  flex: 0 0 auto;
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
  color: var(--accent);
  transition: background 0.18s ease;
}

.collapse-btn:hover {
  background: rgba(62, 224, 198, 0.14);
}

.word-collapsed-meaning {
  margin: 4px 0 0;
  display: -webkit-box;
  overflow: hidden;
  color: var(--text-2);
  font-size: 11.5px;
  line-height: 1.5;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.word-meaning {
  margin: 8px 0 0;
  font-size: 12.5px;
  line-height: 1.65;
  color: var(--text);
}

.word-zh {
  margin: 4px 0 0;
  font-size: 11px;
  color: var(--muted);
}

.word-note {
  margin: 7px 0 0;
  padding: 7px 9px;
  border-radius: 8px;
  background: rgba(246, 180, 92, 0.08);
  border-left: 2px solid rgba(246, 180, 92, 0.45);
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--warm);
}

.word-line {
  display: flex;
  gap: 8px;
  margin: 7px 0 0;
  font-size: 11.5px;
  line-height: 1.55;
  color: var(--text-2);
}

.word-line__label {
  flex: 0 0 auto;
  padding-top: 2px;
  color: var(--accent-2);
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.word-example {
  margin: 7px 0 0;
  padding-left: 10px;
  border-left: 1px solid rgba(148, 180, 216, 0.2);
  font-size: 11.5px;
  line-height: 1.6;
  font-style: italic;
  color: var(--text-2);
}
</style>
