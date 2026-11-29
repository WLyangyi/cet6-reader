<script setup lang="ts">
import { computed, ref } from 'vue'
import { ChevronDown, Image as ImageIcon } from 'lucide-vue-next'
import type { ExampleSentence, TranslationExample, TranslationWordCard } from '../api'
import { termKey } from '../utils'
import { useTranslationStore } from '../stores/translation'
import AudioButton from './AudioButton.vue'
import WordCard from './TranslationWordCard.vue'

const props = defineProps<{ example: TranslationExample; index: number }>()
const store = useTranslationStore()
const showImage = ref(false)

interface Segment {
  text: string
  card?: TranslationWordCard
}

const open = computed(() => store.isRevealed(props.example.id))
const headline = computed(
  () => props.example.sourceZh || props.example.sentences[0]?.zh || '',
)
const wordCount = computed(() =>
  props.example.sentences.reduce((sum, sentence) => sum + sentence.wordCards.length, 0),
)
const activeKeyHere = computed(() =>
  store.activeWordExampleId === props.example.id ? store.activeWordKey : null,
)
const activeCardHere = computed(() =>
  store.activeWordExampleId === props.example.id ? store.activeCard : null,
)

function segmentsFor(sentence: ExampleSentence): Segment[] {
  const map = new Map<string, TranslationWordCard>()
  for (const card of sentence.wordCards) {
    const forms = card.surfaceForms?.length ? card.surfaceForms : [card.term]
    for (const form of forms) map.set(form.toLowerCase(), card)
  }
  const forms = [...map.keys()].sort((a, b) => b.length - a.length)
  if (!forms.length) return [{ text: sentence.reference }]

  const escaped = forms.map((form) => form.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  const expression = new RegExp(`(?<![A-Za-z])(${escaped.join('|')})(?![A-Za-z])`, 'gi')
  const segments: Segment[] = []
  let last = 0
  for (const match of sentence.reference.matchAll(expression)) {
    const index = match.index ?? 0
    if (index > last) segments.push({ text: sentence.reference.slice(last, index) })
    segments.push({ text: match[0], card: map.get(match[0].toLowerCase()) })
    last = index + match[0].length
  }
  if (last < sentence.reference.length) {
    segments.push({ text: sentence.reference.slice(last) })
  }
  return segments
}

function toggleStar(): void {
  const card = activeCardHere.value
  if (!card) return
  const key = termKey(card.term)
  void store.setStarred(key, !store.stateFor(key).starred)
}

function toggleMastered(): void {
  const card = activeCardHere.value
  if (!card) return
  const key = termKey(card.term)
  void store.setMastered(key, !store.stateFor(key).mastered)
}
</script>

<template>
  <article class="ex-card" :class="{ 'is-open': open }" :data-example-id="example.id">
    <button type="button" class="ex-head" @click="store.toggleExample(example.id)">
      <span class="ex-no">例题 {{ String(index + 1).padStart(2, '0') }}</span>
      <div class="ex-head-body">
        <p class="ex-zh">{{ example.title || headline }}</p>
        <p v-if="example.title && headline" class="ex-zh-sub">{{ headline }}</p>
        <div class="ex-meta">
          <span>{{ example.sentences.length }} 句</span>
          <span>{{ wordCount }} 张词卡</span>
          <span v-for="tag in example.tags" :key="tag" class="ex-tag">{{ tag }}</span>
        </div>
      </div>
      <ChevronDown :size="16" class="ex-chevron" :class="{ 'is-open': open }" />
    </button>

    <div v-if="open" class="ex-body">
      <div v-for="sentence in example.sentences" :key="sentence.id" class="ex-sentence">
        <div class="ex-row">
          <span class="ex-label">原文</span>
          <p class="ex-row-text">{{ sentence.zh }}</p>
        </div>
        <div class="ex-row">
          <span class="ex-label is-en">译文</span>
          <p class="ex-row-text ex-en">
            <template v-for="(segment, i) in segmentsFor(sentence)" :key="`${sentence.id}-${i}`">
              <button
                v-if="segment.card"
                type="button"
                class="vocab-hit"
                :class="{ 'is-open': activeKeyHere === termKey(segment.card.term) }"
                :title="`查看 ${segment.card.term} 的知识卡片`"
                @click.stop="store.toggleWord(termKey(segment.card.term), example.id)"
              >
                {{ segment.text }}
              </button>
              <template v-else>{{ segment.text }}</template>
            </template>
          </p>
          <AudioButton :text="sentence.reference" :size="13" />
        </div>
        <p v-if="sentence.focus" class="ex-focus">结构 · {{ sentence.focus }}</p>
        <p v-if="sentence.note" class="ex-note">{{ sentence.note }}</p>
      </div>

      <div v-if="example.breakdown.length" class="ex-section">
        <p class="ex-section-label">逐块拆解</p>
        <div class="breakdown-grid">
          <div v-for="(step, i) in example.breakdown" :key="i" class="breakdown-item">
            <span class="breakdown-no">{{ i + 1 }}</span>
            <div>
              <p class="breakdown-chunk">{{ step.chunk }}</p>
              <p v-if="step.en" class="breakdown-en">{{ step.en }}</p>
              <p v-if="step.note" class="breakdown-note">{{ step.note }}</p>
            </div>
          </div>
        </div>
      </div>

      <div v-if="example.pitfalls.length" class="ex-section">
        <p class="ex-section-label">本题易错</p>
        <ul class="pitfall-list">
          <li v-for="(pitfall, i) in example.pitfalls" :key="i">{{ pitfall }}</li>
        </ul>
      </div>

      <div v-if="activeCardHere" class="ex-wordcard">
        <WordCard
          :card="activeCardHere"
          :state="store.stateFor(termKey(activeCardHere.term))"
          @close="store.closeWord()"
          @toggle-star="toggleStar"
          @toggle-mastered="toggleMastered"
        />
      </div>

      <div v-if="example.image" class="ex-image">
        <button type="button" class="text-btn image-btn" @click="showImage = !showImage">
          <ImageIcon :size="13" />
          {{ showImage ? '收起原题图' : '查看原题图' }}
        </button>
        <img v-if="showImage" :src="example.image" :alt="`${example.title || '例题'} 原图`" />
      </div>
    </div>
  </article>
</template>

<style scoped>
.ex-card {
  border: 1px solid var(--line);
  border-radius: 16px;
  background: linear-gradient(180deg, rgba(16, 29, 48, 0.62), rgba(10, 18, 31, 0.42));
  overflow: hidden;
  transition: border-color 0.18s ease;
}

.ex-card.is-open {
  border-color: rgba(62, 224, 198, 0.3);
}

.ex-head {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  width: 100%;
  padding: 18px 22px;
  border: 0;
  background: transparent;
  text-align: left;
  cursor: pointer;
  color: inherit;
}

.ex-head:hover {
  background: rgba(148, 180, 216, 0.04);
}

.ex-no {
  flex: 0 0 auto;
  margin-top: 2px;
  padding: 3px 9px;
  border: 1px solid rgba(62, 224, 198, 0.24);
  border-radius: 8px;
  background: rgba(62, 224, 198, 0.07);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 700;
}

.ex-head-body {
  flex: 1 1 auto;
  min-width: 0;
}

.ex-zh {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
  line-height: 1.65;
  color: var(--text);
}

.ex-zh-sub {
  margin: 5px 0 0;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--muted);
}

.ex-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 9px;
  font-size: 10.5px;
  color: var(--muted);
}

.ex-tag {
  padding: 1px 7px;
  border-radius: 999px;
  background: rgba(148, 180, 216, 0.1);
  color: var(--text-2);
}

.ex-chevron {
  flex: 0 0 auto;
  margin-top: 4px;
  color: var(--muted);
  transition: transform 0.18s ease;
}

.ex-chevron.is-open {
  transform: rotate(180deg);
  color: var(--accent);
}

.ex-body {
  padding: 0 22px 22px;
}

.ex-sentence {
  padding: 14px 0;
  border-top: 1px solid var(--line);
}

.ex-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.ex-row + .ex-row {
  margin-top: 10px;
}

.ex-label {
  flex: 0 0 auto;
  margin-top: 3px;
  font-size: 9.5px;
  font-weight: 750;
  letter-spacing: 0.1em;
  color: var(--muted);
}

.ex-label.is-en {
  color: var(--accent-2);
}

.ex-row-text {
  flex: 1 1 auto;
  margin: 0;
  font-size: 13px;
  line-height: 1.75;
  color: var(--text-2);
}

.ex-en {
  font-size: 14px;
  color: var(--text);
}

.vocab-hit {
  display: inline;
  padding: 0 1px;
  border: 0;
  border-radius: 4px;
  background: transparent;
  color: inherit;
  font: inherit;
  cursor: pointer;
  text-decoration: underline;
  text-decoration-color: rgba(62, 224, 198, 0.55);
  text-decoration-thickness: 1.5px;
  text-underline-offset: 4px;
  transition: background 0.18s ease, color 0.18s ease;
}

.vocab-hit:hover,
.vocab-hit.is-open {
  color: #e6fffb;
  background: rgba(62, 224, 198, 0.16);
  text-decoration-color: var(--accent);
}

.ex-focus {
  margin: 10px 0 0;
  padding: 6px 10px;
  border-radius: 8px;
  background: rgba(122, 162, 255, 0.08);
  font-size: 11.5px;
  line-height: 1.6;
  color: var(--accent-2);
}

.ex-note {
  margin: 8px 0 0;
  font-size: 11.5px;
  line-height: 1.7;
  color: var(--muted);
}

.ex-section {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px dashed var(--line);
}

.ex-section-label {
  margin: 0 0 10px;
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.12em;
  color: var(--accent);
}

.breakdown-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 8px;
}

.breakdown-item {
  display: flex;
  gap: 9px;
  padding: 9px 11px;
  border: 1px solid rgba(148, 180, 216, 0.12);
  border-radius: 10px;
  background: rgba(7, 13, 23, 0.28);
}

.breakdown-no {
  flex: 0 0 auto;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--accent-2);
}

.breakdown-chunk {
  margin: 0;
  font-size: 12px;
  color: var(--text);
}

.breakdown-en {
  margin: 3px 0 0;
  font-size: 11.5px;
  color: var(--accent-2);
}

.breakdown-note {
  margin: 4px 0 0;
  font-size: 11px;
  line-height: 1.55;
  color: var(--muted);
}

.pitfall-list {
  margin: 0;
  padding-left: 18px;
  font-size: 12px;
  line-height: 1.8;
  color: var(--warm);
}

.ex-wordcard {
  margin-top: 16px;
}

.ex-image {
  margin-top: 14px;
}

.image-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
}

.ex-image img {
  display: block;
  max-width: 100%;
  margin-top: 10px;
  border: 1px solid var(--line);
  border-radius: 10px;
}

@media (max-width: 620px) {
  .ex-head {
    padding: 16px;
  }

  .ex-body {
    padding: 0 16px 18px;
  }
}
</style>
