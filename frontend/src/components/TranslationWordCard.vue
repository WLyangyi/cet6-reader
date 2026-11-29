<script setup lang="ts">
import { computed } from 'vue'
import { BadgeCheck, Star, X } from 'lucide-vue-next'
import type { TranslationWordCard, VocabState } from '../api'
import { useSettingsStore } from '../stores/settings'
import AudioButton from './AudioButton.vue'
import ExpansionGroups from './ExpansionGroups.vue'

const props = defineProps<{ card: TranslationWordCard; state: VocabState }>()

const emit = defineEmits<{
  (event: 'close'): void
  (event: 'toggle-star'): void
  (event: 'toggle-mastered'): void
}>()

const settings = useSettingsStore()

const TIER_LABELS: Record<string, string> = {
  highfreq: '六级高频',
  extended: '扩展词',
  difficult: '难词',
  confusable: '易混词',
}

const tierLabel = computed(() => TIER_LABELS[props.card.tier] ?? props.card.tier)
</script>

<template>
  <article class="t-word-card" :class="`tier-${card.tier}`">
    <header class="t-card-head">
      <div class="t-card-title">
        <span class="t-term">{{ card.term }}</span>
        <span v-if="card.pos" class="t-pos">{{ card.pos }}</span>
        <span v-if="card.ipa" class="t-ipa">{{ card.ipa }}</span>
        <AudioButton :text="card.term" :size="13" />
      </div>
      <div class="t-card-actions">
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
        <button type="button" class="icon-btn" aria-label="收起知识卡片" @click="emit('close')">
          <X :size="14" />
        </button>
      </div>
    </header>

    <div class="t-badges">
      <span class="t-tier">{{ tierLabel }}</span>
      <span v-if="card.frequency" class="t-frequency">真题出现 {{ card.frequency }} 次</span>
    </div>

    <p class="t-meaning">{{ card.meaningInContext }}</p>
    <p v-if="settings.zhHints && card.zhHint" class="t-zh">{{ card.zhHint }}</p>
    <p v-if="card.collocation" class="t-line">
      <span class="t-label">搭配</span><span>{{ card.collocation }}</span>
    </p>
    <p v-if="card.example" class="t-example">{{ card.example }}</p>
    <p v-if="card.note" class="t-note">{{ card.note }}</p>

    <ExpansionGroups v-if="card.expansionGroups?.length" :groups="card.expansionGroups" />
  </article>
</template>

<style scoped>
.t-word-card {
  padding: 14px 16px;
  border: 1px solid rgba(62, 224, 198, 0.2);
  border-left: 2px solid rgba(62, 224, 198, 0.62);
  border-radius: 12px;
  background: linear-gradient(180deg, rgba(62, 224, 198, 0.08), rgba(62, 224, 198, 0.02));
}

.t-word-card.tier-extended {
  border-color: rgba(122, 162, 255, 0.22);
  border-left-color: rgba(122, 162, 255, 0.7);
  background: linear-gradient(180deg, rgba(122, 162, 255, 0.08), rgba(122, 162, 255, 0.02));
}

.t-word-card.tier-difficult {
  border-color: rgba(246, 180, 92, 0.24);
  border-left-color: rgba(246, 180, 92, 0.75);
  background: linear-gradient(180deg, rgba(246, 180, 92, 0.08), rgba(246, 180, 92, 0.02));
}

.t-word-card.tier-confusable {
  border-color: rgba(255, 122, 138, 0.24);
  border-left-color: rgba(255, 122, 138, 0.75);
  background: linear-gradient(180deg, rgba(255, 122, 138, 0.08), rgba(255, 122, 138, 0.02));
}

.t-card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}

.t-card-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  min-width: 0;
}

.t-term {
  font-family: var(--font-display);
  font-size: 16px;
  font-weight: 600;
  color: var(--text);
}

.t-pos,
.t-ipa {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--muted);
}

.t-card-actions {
  display: flex;
  gap: 1px;
  flex: 0 0 auto;
}

.t-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}

.t-tier,
.t-frequency {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 10px;
  line-height: 1.5;
  color: var(--accent);
  background: rgba(62, 224, 198, 0.12);
}

.tier-extended .t-tier {
  color: var(--accent-2);
  background: rgba(122, 162, 255, 0.12);
}

.tier-difficult .t-tier {
  color: var(--warm);
  background: rgba(246, 180, 92, 0.12);
}

.tier-confusable .t-tier {
  color: var(--danger);
  background: rgba(255, 122, 138, 0.12);
}

.t-frequency {
  color: var(--muted);
  background: rgba(148, 180, 216, 0.1);
}

.t-meaning {
  margin: 9px 0 0;
  font-size: 12.5px;
  line-height: 1.65;
  color: var(--text);
}

.t-zh {
  margin: 4px 0 0;
  font-size: 11px;
  color: var(--muted);
}

.t-line {
  display: flex;
  gap: 8px;
  margin: 8px 0 0;
  font-size: 11.5px;
  line-height: 1.6;
  color: var(--text-2);
}

.t-label {
  flex: 0 0 auto;
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.1em;
  color: var(--accent-2);
}

.t-example {
  margin: 8px 0 0;
  padding-left: 10px;
  border-left: 1px solid rgba(148, 180, 216, 0.2);
  font-size: 11.5px;
  line-height: 1.6;
  font-style: italic;
  color: var(--text-2);
}

.t-note {
  margin: 8px 0 0;
  padding: 7px 9px;
  border-radius: 8px;
  border-left: 2px solid rgba(246, 180, 92, 0.45);
  background: rgba(246, 180, 92, 0.08);
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--warm);
}
</style>
