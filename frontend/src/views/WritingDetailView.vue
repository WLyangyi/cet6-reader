<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import {
  ArrowLeft,
  BookOpen,
  Check,
  Copy,
  Eye,
  EyeOff,
  FileText,
  Lightbulb,
} from 'lucide-vue-next'
import { api, type EssaySample, type EssaySampleSummary, type SampleSentence } from '../api'

const route = useRoute()
const sample = ref<EssaySample | null>(null)
const loading = ref(true)
const error = ref<string | null>(null)
const showAllZh = ref(false)
const opened = ref<Set<string>>(new Set())
const copied = ref<string | null>(null)

const sampleId = computed(() => String(route.params.id ?? ''))

function isOpen(sentence: SampleSentence): boolean {
  return showAllZh.value || opened.value.has(sentence.id)
}

function toggleSentence(sentence: SampleSentence): void {
  const next = new Set(opened.value)
  if (next.has(sentence.id)) next.delete(sentence.id)
  else next.add(sentence.id)
  opened.value = next
}

function toggleAll(): void {
  showAllZh.value = !showAllZh.value
  if (!showAllZh.value) opened.value = new Set()
}

async function copy(text: string, key: string): Promise<void> {
  try {
    await navigator.clipboard.writeText(text)
    copied.value = key
    window.setTimeout(() => {
      if (copied.value === key) copied.value = null
    }, 1600)
  } catch {
    copied.value = null
  }
}

async function load(): Promise<void> {
  if (!sampleId.value) return
  loading.value = true
  error.value = null
  try {
    sample.value = await api.getEssaySample(sampleId.value)
    opened.value = new Set()
    showAllZh.value = false
  } catch (cause) {
    sample.value = null
    error.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch(sampleId, () => void load())
</script>

<template>
  <div class="wd-page">
    <div class="wd-back-row">
      <RouterLink to="/writing" class="back-link"><ArrowLeft :size="14" /> 返回范文库</RouterLink>
      <RouterLink v-if="sample?.templateId" :to="`/essay/${sample.templateId}`" class="back-link">
        <ArrowLeft :size="14" /> 看看套用的模板
      </RouterLink>
    </div>

    <div v-if="loading" class="wd-state">正在加载范文…</div>
    <div v-else-if="error" class="error-box">{{ error }}</div>

    <template v-else-if="sample">
      <header class="wd-head">
        <div class="wd-head-top">
          <span class="wd-category">{{ sample.category }}</span>
          <span class="wd-count"><FileText :size="13" /> {{ sample.wordCount }} 词 · {{ sample.wordRange }}</span>
        </div>
        <h1 class="display">{{ sample.title }}</h1>
        <p class="wd-topic">{{ sample.topic }} · {{ sample.source }}</p>
      </header>

      <section class="wd-card topic-card">
        <div class="wd-card-head">
          <h2><FileText :size="16" /> 题目</h2>
          <span class="wd-pill">{{ sample.wordRange }}</span>
        </div>
        <p class="wd-en">{{ sample.directions }}</p>
        <p class="wd-zh">{{ sample.directionsZh }}</p>
        <div class="given-box">
          <p class="wd-block-label">必须照抄的首句</p>
          <p class="given-en">{{ sample.givenSentence }}</p>
          <p class="given-zh">{{ sample.givenSentenceZh }}</p>
        </div>
        <div class="wd-options">
          <span v-for="option in sample.optionsUsed" :key="option" class="wd-pill">{{ option }}</span>
        </div>
      </section>

      <div class="wd-toolbar">
        <p class="wd-hint">点句子展开中文译文和模板出处，再点一次收回。</p>
        <div class="wd-actions">
          <button type="button" class="btn btn-sm" @click="toggleAll">
            <EyeOff v-if="showAllZh" :size="13" />
            <Eye v-else :size="13" />
            {{ showAllZh ? '收起全部译文' : '显示全部译文' }}
          </button>
          <button type="button" class="btn btn-sm" @click="copy(sample.fullText, 'full')">
            <Check v-if="copied === 'full'" :size="13" />
            <Copy v-else :size="13" />
            {{ copied === 'full' ? '已复制' : '复制全文' }}
          </button>
        </div>
      </div>

      <section v-for="paragraph in sample.paragraphs" :key="paragraph.id" class="wd-card paragraph-card">
        <div class="wd-card-head">
          <h2><BookOpen :size="16" /> {{ paragraph.name }}</h2>
          <span class="wd-pill">{{ paragraph.sentences.length }} 句</span>
        </div>
        <div class="sentence-list">
          <div
            v-for="sentence in paragraph.sentences"
            :key="sentence.id"
            class="sentence"
            :class="{ 'is-open': isOpen(sentence) }"
          >
            <button type="button" class="sentence-en" @click="toggleSentence(sentence)">
              <span class="sentence-text">{{ sentence.en }}</span>
              <span class="sentence-hint">{{ isOpen(sentence) ? '收起' : '译文 + 出处' }}</span>
            </button>
            <div v-if="isOpen(sentence)" class="sentence-body">
              <p class="sentence-zh">{{ sentence.zh }}</p>
              <p class="sentence-source"><Lightbulb :size="12" /> {{ sentence.source }}</p>
              <p v-if="sentence.note" class="sentence-note">{{ sentence.note }}</p>
            </div>
          </div>
        </div>
      </section>

      <section v-if="sample.notes.length" class="wd-card notes-card">
        <div class="wd-card-head"><h2><Lightbulb :size="16" /> 写作说明</h2></div>
        <ul>
          <li v-for="(note, index) in sample.notes" :key="index">{{ note }}</li>
        </ul>
      </section>
    </template>
  </div>
</template>

<style scoped>
.wd-page { display: flex; flex-direction: column; gap: 18px; }
.wd-back-row { display: flex; flex-wrap: wrap; gap: 16px; }
.back-link { display: inline-flex; align-items: center; gap: 6px; width: fit-content; font-size: 12px; color: var(--muted); text-decoration: none; }
.back-link:hover { color: var(--accent); }
.wd-state { padding: 40px 0; color: var(--muted); font-size: 13px; }
.error-box { padding: 12px 14px; border: 1px solid rgba(255, 122, 138, 0.3); border-radius: 10px; background: rgba(255, 122, 138, 0.07); color: var(--danger); font-size: 12px; }
.wd-head { padding: 24px 26px 26px; border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, rgba(16, 29, 48, 0.7), rgba(10, 18, 31, 0.45)); }
.wd-head-top { display: flex; align-items: center; flex-wrap: wrap; gap: 12px; }
.wd-category { padding: 3px 10px; border-radius: 999px; background: rgba(62, 224, 198, 0.1); color: var(--accent); font-size: 11px; }
.wd-count { display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; color: var(--muted); }
.wd-head h1 { margin: 14px 0 0; font-size: clamp(24px, 3vw, 34px); line-height: 1.25; }
.wd-topic { margin: 10px 0 0; font-size: 12px; color: var(--accent-2); }
.wd-card { padding: 20px 22px 22px; border: 1px solid var(--line); border-radius: 16px; background: linear-gradient(180deg, rgba(16, 29, 48, 0.55), rgba(10, 18, 31, 0.35)); }
.wd-card-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 14px; }
.wd-card-head h2 { display: flex; align-items: center; gap: 8px; margin: 0; font-size: 16px; font-weight: 600; color: var(--text); }
.wd-pill { padding: 2px 9px; border-radius: 999px; background: rgba(148, 180, 216, 0.1); color: var(--text-2); font-size: 10.5px; }
.wd-en { margin: 0; font-size: 13px; line-height: 1.85; color: var(--text); }
.wd-zh { margin: 10px 0 0; font-size: 12px; line-height: 1.8; color: var(--text-2); }
.wd-block-label { margin: 0 0 6px; font-size: 10px; font-weight: 750; letter-spacing: 0.1em; color: var(--accent); }
.given-box { margin-top: 16px; padding: 12px 14px; border-left: 2px solid rgba(62, 224, 198, 0.5); border-radius: 0 10px 10px 0; background: rgba(62, 224, 198, 0.06); }
.given-en { margin: 0; font-size: 13px; line-height: 1.75; color: var(--text); }
.given-zh { margin: 7px 0 0; font-size: 12px; line-height: 1.7; color: var(--text-2); }
.wd-options { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 14px; }
.wd-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap; }
.wd-hint { margin: 0; font-size: 11.5px; color: var(--muted); }
.wd-actions { display: flex; gap: 8px; }
.sentence-list { display: flex; flex-direction: column; gap: 8px; }
.sentence { border: 1px solid rgba(148, 180, 216, 0.12); border-radius: 11px; background: rgba(7, 13, 23, 0.25); overflow: hidden; transition: border-color 0.18s ease; }
.sentence.is-open { border-color: rgba(62, 224, 198, 0.3); }
.sentence-en { display: flex; align-items: flex-start; gap: 12px; width: 100%; padding: 12px 14px; border: 0; background: transparent; color: inherit; text-align: left; cursor: pointer; }
.sentence-en:hover { background: rgba(148, 180, 216, 0.04); }
.sentence-text { flex: 1 1 auto; font-size: 13.5px; line-height: 1.8; color: var(--text); }
.sentence-hint { flex: 0 0 auto; font-size: 10.5px; color: var(--muted); }
.sentence.is-open .sentence-hint { color: var(--accent); }
.sentence-body { padding: 0 14px 14px; }
.sentence-zh { margin: 0; padding-top: 10px; border-top: 1px dashed var(--line); font-size: 12.5px; line-height: 1.8; color: var(--text-2); }
.sentence-source { display: flex; align-items: center; gap: 6px; margin: 8px 0 0; font-size: 11px; color: var(--accent); }
.sentence-note { margin: 6px 0 0; font-size: 11px; line-height: 1.7; color: var(--muted); }
.notes-card ul { margin: 0; padding-left: 18px; font-size: 12px; line-height: 1.85; color: var(--text-2); }
@media (max-width: 620px) { .wd-head { padding: 20px 18px; } .wd-card { padding: 18px 16px; } }
</style>
