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
  Lightbulb,
  PenLine,
} from 'lucide-vue-next'
import { api, type Essay, type EssayOption, type UpgradeNote } from '../api'

const route = useRoute()
const essay = ref<Essay | null>(null)
const loading = ref(true)
const error = ref<string | null>(null)
const showOriginal = ref(false)
const copied = ref<string | null>(null)

const essayId = computed(() => String(route.params.id ?? ''))

interface Segment {
  text: string
  slot: boolean
}

function slotsOf(text: string): Segment[] {
  return text.split(/(\{[^{}]+\})/g).filter(Boolean).map((text) => ({
    text,
    slot: /^\{[^{}]+\}$/.test(text),
  }))
}

async function load(): Promise<void> {
  if (!essayId.value) return
  loading.value = true
  error.value = null
  try {
    essay.value = await api.getEssay(essayId.value)
  } catch (cause) {
    essay.value = null
    error.value = cause instanceof Error ? cause.message : String(cause)
  } finally {
    loading.value = false
  }
}

function roleLabel(role: string): string {
  return role === 'intro' ? '开头段' : role === 'body' ? '论证段' : '结尾段'
}

function optionSentence(option: EssayOption): string {
  const connective = option.connective.startsWith('（') ? '' : `${option.connective} `
  return `${connective}${option.upgraded}`
}

function upgradeLines(notes: UpgradeNote[]): UpgradeNote[] {
  return notes.filter((note) => note.original !== note.upgraded)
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

onMounted(load)
watch(essayId, () => void load())
</script>

<template>
  <div class="ed-page">
    <div class="ed-back-row">
      <RouterLink to="/essay" class="back-link"><ArrowLeft :size="14" /> 返回作文模板目录</RouterLink>
    </div>

    <div v-if="loading" class="ed-state">正在加载作文模板…</div>
    <div v-else-if="error" class="error-box">{{ error }}</div>

    <template v-else-if="essay">
      <header class="ed-head">
        <div class="ed-head-top">
          <span class="ed-category">{{ essay.category }}</span>
          <span v-if="essay.wordRange" class="ed-count"><PenLine :size="13" /> {{ essay.wordRange }}</span>
        </div>
        <h1 class="display">{{ essay.title }}</h1>
        <p class="ed-pattern">{{ essay.pattern }}</p>
        <p class="ed-summary">{{ essay.summary }}</p>
        <p v-if="essay.source" class="ed-source">来源：{{ essay.source }}</p>
      </header>

      <div class="ed-toolbar">
        <p class="ed-hint">默认展示升级后的成句；点「显示原句对照」逐处看换了什么。</p>
        <div class="ed-actions">
          <button type="button" class="btn btn-sm" @click="showOriginal = !showOriginal">
            <EyeOff v-if="showOriginal" :size="13" />
            <Eye v-else :size="13" />
            {{ showOriginal ? '收起原句对照' : '显示原句对照' }}
          </button>
          <button
            type="button"
            class="btn btn-sm"
            @click="copy(essay.sections.map((section) => section.template).join('\n'), 'template')"
          >
            <Check v-if="copied === 'template'" :size="13" />
            <Copy v-else :size="13" />
            {{ copied === 'template' ? '已复制' : '复制模板' }}
          </button>
        </div>
      </div>

      <div v-if="essay.notes.length" class="ed-notes">
        <p class="ed-label"><Lightbulb :size="13" /> 使用提醒</p>
        <ul>
          <li v-for="(note, index) in essay.notes" :key="index">{{ note }}</li>
        </ul>
      </div>

      <section v-for="section in essay.sections" :key="section.id" class="ed-section">
        <div class="section-head">
          <div>
            <h2><BookOpen :size="16" /> {{ section.name }}</h2>
            <p>{{ roleLabel(section.role) }} · {{ section.hint }}</p>
          </div>
        </div>

        <div class="ed-template">
          <p class="ed-block-label">升级后模板</p>
          <p class="ed-en">
            <template v-for="(segment, index) in slotsOf(section.template)" :key="index">
              <span v-if="segment.slot" class="slot">{{ segment.text }}</span>
              <template v-else>{{ segment.text }}</template>
            </template>
          </p>
        </div>

        <div v-if="showOriginal && section.original" class="ed-original">
          <p class="ed-block-label">原模板</p>
          <p class="ed-en">{{ section.original }}</p>
        </div>

        <div v-if="showOriginal && upgradeLines(section.upgrades).length" class="ed-upgrades">
          <div v-for="(note, index) in upgradeLines(section.upgrades)" :key="index" class="upgrade-row">
            <span class="upgrade-no">{{ index + 1 }}</span>
            <div>
              <p class="upgrade-pair"><span>{{ note.original }}</span> → <strong>{{ note.upgraded }}</strong></p>
              <p class="upgrade-note">{{ note.note }}</p>
            </div>
          </div>
        </div>

        <div v-if="section.options.length" class="ed-options">
          <p class="ed-block-label">备选论据（五选三）</p>
          <article v-for="option in section.options" :key="option.id" class="option-card">
            <div class="option-top">
              <span class="option-label">{{ option.label }}</span>
              <span class="option-connective">{{ option.connective }}</span>
              <button
                type="button"
                class="icon-btn"
                :title="`复制 ${option.label} 升级句`"
                @click="copy(optionSentence(option), option.id)"
              >
                <Check v-if="copied === option.id" :size="13" />
                <Copy v-else :size="13" />
              </button>
            </div>
            <p class="option-en">
              <template v-for="(segment, index) in slotsOf(option.upgraded)" :key="index">
                <span v-if="segment.slot" class="slot">{{ segment.text }}</span>
                <template v-else>{{ segment.text }}</template>
              </template>
            </p>
            <p v-if="option.note" class="option-note">{{ option.note }}</p>

            <div v-if="showOriginal" class="option-body">
              <p class="ed-block-label">原句</p>
              <p class="option-original">{{ option.original }}</p>
              <div v-for="(note, index) in upgradeLines(option.upgrades)" :key="index" class="upgrade-row">
                <span class="upgrade-no">{{ index + 1 }}</span>
                <div>
                  <p class="upgrade-pair"><span>{{ note.original }}</span> → <strong>{{ note.upgraded }}</strong></p>
                  <p class="upgrade-note">{{ note.note }}</p>
                </div>
              </div>
            </div>
          </article>
        </div>

        <div v-if="section.tips.length" class="ed-tips">
          <p v-for="(tip, index) in section.tips" :key="index">· {{ tip }}</p>
        </div>
      </section>

      <section class="ed-section">
        <div class="section-head">
          <div>
            <h2><PenLine :size="16" /> 占位符填法示例</h2>
            <p>同一个槽位，三个六级高频话题怎么填</p>
          </div>
        </div>
        <div class="ph-grid">
          <div v-for="placeholder in essay.placeholders" :key="placeholder.token" class="ph-card">
            <p class="ph-token">{{ placeholder.token }}</p>
            <p class="ph-meaning">{{ placeholder.meaning }}</p>
            <p v-for="(example, index) in placeholder.examples" :key="index" class="ph-example">{{ example }}</p>
          </div>
        </div>
      </section>

      <section class="ed-section">
        <div class="section-head">
          <div>
            <h2><Lightbulb :size="16" /> 升级速查表</h2>
            <p>词汇替换与句式升级</p>
          </div>
        </div>
        <div class="table-wrap">
          <table class="ed-table">
            <thead>
              <tr><th>原表达</th><th>升级表达</th><th>说明</th></tr>
            </thead>
            <tbody>
              <tr v-for="(entry, index) in essay.vocabUpgrades" :key="`v-${index}`">
                <td>{{ entry.original }}</td>
                <td class="upgraded-cell">{{ entry.upgraded }}</td>
                <td>{{ entry.note }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="table-wrap">
          <table class="ed-table">
            <thead>
              <tr><th>原句式</th><th>升级句式</th><th>说明</th></tr>
            </thead>
            <tbody>
              <tr v-for="(entry, index) in essay.patternUpgrades" :key="`p-${index}`">
                <td>{{ entry.original }}</td>
                <td class="upgraded-cell">{{ entry.upgraded }}</td>
                <td>{{ entry.note }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section v-if="essay.sampleEssay" class="ed-section">
        <div class="section-head">
          <div>
            <h2><BookOpen :size="16" /> 完整范文示例</h2>
            <p>话题：阅读纸质书 · 按五选三挑选 ①②③ 写成</p>
          </div>
          <button type="button" class="btn btn-sm" @click="copy(essay.sampleEssay, 'sample')">
            <Check v-if="copied === 'sample'" :size="13" />
            <Copy v-else :size="13" />
            {{ copied === 'sample' ? '已复制' : '复制范文' }}
          </button>
        </div>
        <p class="sample-en">{{ essay.sampleEssay }}</p>
      </section>
    </template>
  </div>
</template>

<style scoped>
.ed-page { display: flex; flex-direction: column; gap: 18px; }
.ed-back-row { display: flex; flex-wrap: wrap; gap: 16px; }
.back-link { display: inline-flex; align-items: center; gap: 6px; width: fit-content; font-size: 12px; color: var(--muted); text-decoration: none; }
.back-link:hover { color: var(--accent); }
.ed-state { padding: 40px 0; color: var(--muted); font-size: 13px; }
.error-box { padding: 12px 14px; border: 1px solid rgba(255, 122, 138, 0.3); border-radius: 10px; background: rgba(255, 122, 138, 0.07); color: var(--danger); font-size: 12px; }
.ed-head { padding: 24px 26px 26px; border: 1px solid var(--line); border-radius: 18px; background: linear-gradient(180deg, rgba(16, 29, 48, 0.7), rgba(10, 18, 31, 0.45)); }
.ed-head-top { display: flex; align-items: center; flex-wrap: wrap; gap: 12px; }
.ed-category { padding: 3px 10px; border-radius: 999px; background: rgba(62, 224, 198, 0.1); color: var(--accent); font-size: 11px; }
.ed-count { display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; color: var(--muted); }
.ed-head h1 { margin: 14px 0 0; font-size: clamp(24px, 3vw, 34px); line-height: 1.25; }
.ed-pattern { margin: 12px 0 0; font-family: var(--font-mono); font-size: 12.5px; line-height: 1.7; color: var(--accent-2); }
.ed-summary { margin: 12px 0 0; max-width: 78ch; font-size: 13px; line-height: 1.85; color: var(--text-2); }
.ed-source { margin: 10px 0 0; font-size: 11px; color: var(--muted); }
.ed-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap; }
.ed-hint { margin: 0; font-size: 11.5px; line-height: 1.7; color: var(--muted); }
.ed-actions { display: flex; gap: 8px; }
.ed-notes { padding: 14px 18px; border-left: 2px solid rgba(246, 180, 92, 0.55); border-radius: 0 10px 10px 0; background: rgba(246, 180, 92, 0.06); }
.ed-label { display: inline-flex; align-items: center; gap: 6px; margin: 0; font-size: 11px; font-weight: 700; color: var(--warm); }
.ed-notes ul { margin: 9px 0 0; padding-left: 18px; font-size: 12px; line-height: 1.85; color: var(--text-2); }
.ed-section { display: flex; flex-direction: column; gap: 14px; padding: 20px 22px 22px; border: 1px solid var(--line); border-radius: 16px; background: linear-gradient(180deg, rgba(16, 29, 48, 0.55), rgba(10, 18, 31, 0.35)); }
.section-head { display: flex; align-items: center; justify-content: space-between; gap: 14px; }
.section-head h2 { display: flex; align-items: center; gap: 8px; margin: 0; font-size: 17px; font-weight: 600; color: var(--text); }
.section-head p { margin: 5px 0 0; font-size: 11.5px; line-height: 1.6; color: var(--muted); }
.ed-block-label { margin: 0 0 7px; font-size: 10px; font-weight: 750; letter-spacing: 0.12em; color: var(--accent); }
.ed-template, .ed-original { padding: 14px 16px; border: 1px solid rgba(62, 224, 198, 0.22); border-radius: 12px; background: rgba(62, 224, 198, 0.05); }
.ed-original { border-color: var(--line); background: rgba(7, 13, 23, 0.28); }
.ed-original .ed-block-label { color: var(--muted); }
.ed-en { margin: 0; font-size: 14px; line-height: 1.9; color: var(--text); }
.slot { padding: 1px 5px; border-radius: 6px; background: rgba(122, 162, 255, 0.14); color: var(--accent-2); font-family: var(--font-mono); font-size: 12.5px; white-space: nowrap; }
.ed-upgrades { display: flex; flex-direction: column; gap: 8px; }
.upgrade-row { display: flex; gap: 10px; padding: 10px 12px; border: 1px solid rgba(148, 180, 216, 0.12); border-radius: 10px; background: rgba(7, 13, 23, 0.28); }
.upgrade-no { flex: 0 0 auto; font-family: var(--font-mono); font-size: 11px; color: var(--accent-2); }
.upgrade-pair { margin: 0; font-size: 12px; line-height: 1.7; color: var(--text-2); }
.upgrade-pair strong { color: var(--accent); font-weight: 600; }
.upgrade-note { margin: 5px 0 0; font-size: 11.5px; line-height: 1.7; color: var(--muted); }
.ed-options { display: flex; flex-direction: column; gap: 10px; }
.option-card { padding: 14px 16px; border: 1px solid var(--line); border-radius: 12px; background: rgba(7, 13, 23, 0.25); }
.option-top { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.option-label { font-size: 12.5px; font-weight: 600; color: var(--text); }
.option-connective { padding: 2px 8px; border-radius: 999px; background: rgba(148, 180, 216, 0.1); color: var(--accent-2); font-family: var(--font-mono); font-size: 10.5px; }
.icon-btn { display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; margin-left: auto; border: 1px solid var(--line); border-radius: 7px; background: transparent; color: var(--muted); cursor: pointer; }
.icon-btn:hover { color: var(--accent); border-color: rgba(62, 224, 198, 0.4); }
.option-en { margin: 10px 0 0; font-size: 13.5px; line-height: 1.85; color: var(--text); }
.option-note { margin: 8px 0 0; font-size: 11.5px; line-height: 1.7; color: var(--muted); }
.option-body { margin-top: 14px; padding-top: 12px; border-top: 1px dashed var(--line); display: flex; flex-direction: column; gap: 8px; }
.option-original { margin: 0; font-size: 12.5px; line-height: 1.8; color: var(--text-2); }
.ed-tips { display: flex; flex-direction: column; gap: 4px; font-size: 11.5px; line-height: 1.75; color: var(--muted); }
.ph-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px; }
.ph-card { padding: 12px 14px; border: 1px solid var(--line); border-radius: 11px; background: rgba(7, 13, 23, 0.25); }
.ph-token { margin: 0; font-family: var(--font-mono); font-size: 12px; color: var(--accent-2); word-break: break-all; }
.ph-meaning { margin: 7px 0 0; font-size: 11.5px; line-height: 1.7; color: var(--text-2); }
.ph-example { margin: 5px 0 0; font-size: 11px; color: var(--muted); }
.table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 11px; }
.ed-table { width: 100%; border-collapse: collapse; font-size: 12px; }
.ed-table th { padding: 10px 12px; text-align: left; font-size: 10.5px; letter-spacing: 0.08em; color: var(--accent); background: rgba(62, 224, 198, 0.05); border-bottom: 1px solid var(--line); }
.ed-table td { padding: 9px 12px; color: var(--text-2); border-bottom: 1px solid rgba(148, 180, 216, 0.08); line-height: 1.6; vertical-align: top; }
.ed-table tr:last-child td { border-bottom: 0; }
.upgraded-cell { color: var(--text) !important; font-weight: 600; }
.sample-en { margin: 0; padding: 16px 18px; border: 1px solid var(--line); border-radius: 12px; background: rgba(7, 13, 23, 0.28); font-size: 13.5px; line-height: 2; color: var(--text); }
@media (max-width: 620px) { .ed-head { padding: 20px 18px; } .ed-section { padding: 18px 16px; } }
</style>
