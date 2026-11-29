<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { Download, RefreshCw, Upload, Volume2 } from 'lucide-vue-next'
import { api, type Health } from '../api'
import { useSpeech } from '../composables/useSpeech'
import { useSettingsStore } from '../stores/settings'
import { downloadJson } from '../utils'

const settings = useSettingsStore()
const { speak } = useSpeech()

const fileInput = ref<HTMLInputElement | null>(null)
const busy = ref(false)
const status = ref('')
const health = ref<Health | null>(null)

function setStatus(message: string): void {
  status.value = message
  window.setTimeout(() => {
    if (status.value === message) status.value = ''
  }, 4500)
}

function errorText(cause: unknown): string {
  return cause instanceof Error ? cause.message : String(cause)
}

async function exportBackup(): Promise<void> {
  busy.value = true
  try {
    const data = await api.exportState()
    const date = new Date().toISOString().slice(0, 10)
    downloadJson(`cet6-backup-${date}.json`, data)
    setStatus('备份已导出')
  } catch (cause) {
    setStatus(`导出失败：${errorText(cause)}`)
  } finally {
    busy.value = false
  }
}

async function importBackup(event: Event): Promise<void> {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return

  try {
    const text = await file.text()
    const parsed = JSON.parse(text)
    const state = parsed.state ?? parsed
    if (!window.confirm('导入会覆盖当前阅读进度、成绩和词汇状态，确定继续吗？')) {
      input.value = ''
      return
    }
    busy.value = true
    await api.importState(state)
    setStatus('备份导入成功')
  } catch (cause) {
    setStatus(`导入失败：${errorText(cause)}`)
  } finally {
    busy.value = false
    input.value = ''
  }
}

async function refreshArticles(): Promise<void> {
  busy.value = true
  try {
    const data = await api.reloadArticles()
    setStatus(
      `已刷新：${data.count} 篇文章${data.errors.length ? `，${data.errors.length} 个错误` : ''}`,
    )
    await loadHealth()
  } catch (cause) {
    setStatus(`刷新失败：${errorText(cause)}`)
  } finally {
    busy.value = false
  }
}

async function loadHealth(): Promise<void> {
  try {
    health.value = await api.health()
  } catch {
    health.value = null
  }
}

function testVoice(): void {
  speak(
    'Small habits help us improve without turning self-improvement into another source of stress.',
  )
}

onMounted(loadHealth)
</script>

<template>
  <div class="settings-page">
    <header class="settings-head">
      <p class="eyebrow">SETTINGS</p>
      <h1 class="display">设置</h1>
      <p class="subtitle">阅读偏好、发音、备份与文章刷新。</p>
    </header>

    <section class="settings-card card">
      <header class="card-head">
        <p class="eyebrow">READING</p>
        <h2 class="display">阅读偏好</h2>
      </header>

      <div class="setting-row">
        <div class="setting-copy">
          <strong>中文提示</strong>
          <p>在英文释义下方显示中文语感提示。关闭后只保留英文解释。</p>
        </div>
        <button
          type="button"
          class="switch"
          :class="{ 'is-on': settings.zhHints }"
          :aria-pressed="settings.zhHints"
          @click="settings.zhHints = !settings.zhHints"
        >
          <span></span>
        </button>
      </div>

      <div class="setting-row">
        <div class="setting-copy">
          <strong>发音语速</strong>
          <p>浏览器 TTS 朗读速度：{{ settings.speechRate.toFixed(2) }}x</p>
        </div>
        <div class="rate-control">
          <input
            type="range"
            min="0.6"
            max="1.2"
            step="0.05"
            v-model.number="settings.speechRate"
          />
          <button type="button" class="btn btn-sm" @click="testVoice">
            <Volume2 :size="13" /> 试听
          </button>
        </div>
      </div>
    </section>

    <section class="settings-card card">
      <header class="card-head">
        <p class="eyebrow">DATA</p>
        <h2 class="display">数据与备份</h2>
      </header>

      <div class="setting-row">
        <div class="setting-copy">
          <strong>导出备份</strong>
          <p>把阅读进度、成绩、词汇掌握状态导出为 JSON。</p>
        </div>
        <button type="button" class="btn" :disabled="busy" @click="exportBackup">
          <Download :size="14" /> 导出
        </button>
      </div>

      <div class="setting-row">
        <div class="setting-copy">
          <strong>导入备份</strong>
          <p>导入会覆盖当前记录，建议先导出。</p>
        </div>
        <button type="button" class="btn" :disabled="busy" @click="fileInput?.click()">
          <Upload :size="14" /> 选择文件
        </button>
        <input
          ref="fileInput"
          type="file"
          accept=".json,application/json"
          class="hidden-input"
          @change="importBackup"
        />
      </div>

      <div class="setting-row">
        <div class="setting-copy">
          <strong>刷新文章</strong>
          <p>新增或修改 <span class="mono">content/articles</span> 下的 JSON 后重新扫描。</p>
        </div>
        <button type="button" class="btn" :disabled="busy" @click="refreshArticles">
          <RefreshCw :size="14" /> 刷新
        </button>
      </div>

      <div class="setting-row">
        <div class="setting-copy">
          <strong>数据位置</strong>
          <p class="mono data-path">data/cet6.db</p>
        </div>
        <span class="pill">SQLite</span>
      </div>

      <p v-if="status" class="status">{{ status }}</p>

      <div v-if="health?.content_errors.length" class="warning">
        <strong>内容加载错误</strong>
        <p v-for="item in health.content_errors" :key="item">{{ item }}</p>
      </div>
    </section>

    <section class="settings-card card">
      <header class="card-head">
        <p class="eyebrow">ABOUT</p>
        <h2 class="display">关于</h2>
      </header>
      <p class="about">
        六级精读 · Midnight Study。Vue 3 + FastAPI + SQLite；文章内容由对话生成，学习记录只存在本机。
      </p>
      <div class="about-meta">
        <span class="pill">v0.1.0</span>
        <span class="pill">本地单机</span>
        <span class="pill">离线可用</span>
      </div>
    </section>
  </div>
</template>

<style scoped>
.settings-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
  width: min(880px, 100%);
  margin: 0 auto;
}

.settings-head {
  padding-bottom: 6px;
}

.settings-head h1 {
  margin: 10px 0 6px;
  font-size: clamp(32px, 4vw, 46px);
  line-height: 1.08;
}

.subtitle {
  margin: 0;
  color: var(--text-2);
  font-size: 13px;
}

.settings-card {
  padding: 22px 24px;
}

.card-head {
  margin-bottom: 8px;
}

.card-head h2 {
  margin: 7px 0 0;
  font-size: 22px;
}

.setting-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 16px 0;
}

.setting-row + .setting-row {
  border-top: 1px solid rgba(148, 180, 216, 0.08);
}

.setting-copy {
  min-width: 0;
}

.setting-copy strong {
  display: block;
  color: var(--text);
  font-size: 13px;
  font-weight: 600;
}

.setting-copy p {
  max-width: 560px;
  margin: 5px 0 0;
  color: var(--muted);
  font-size: 11.5px;
  line-height: 1.65;
}

.switch {
  position: relative;
  flex: 0 0 auto;
  width: 44px;
  height: 24px;
  padding: 0;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  background: rgba(148, 180, 216, 0.08);
  transition: background 0.2s ease, border-color 0.2s ease;
}

.switch span {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: var(--text-2);
  transition: transform 0.2s ease, background 0.2s ease;
}

.switch.is-on {
  border-color: rgba(62, 224, 198, 0.45);
  background: rgba(62, 224, 198, 0.18);
}

.switch.is-on span {
  background: var(--accent);
  transform: translateX(20px);
}

.rate-control {
  display: flex;
  align-items: center;
  gap: 12px;
}

.rate-control input[type="range"] {
  width: 150px;
  accent-color: var(--accent);
}

.hidden-input {
  display: none;
}

.status {
  margin: 10px 0 0;
  color: var(--accent);
  font-size: 12px;
}

.warning {
  margin-top: 12px;
  padding: 12px 14px;
  border: 1px solid rgba(246, 180, 92, 0.24);
  border-radius: 11px;
  background: rgba(246, 180, 92, 0.07);
  color: var(--warm);
  font-size: 12px;
}

.warning strong {
  display: block;
  margin-bottom: 4px;
}

.warning p {
  margin: 2px 0 0;
  color: var(--text-2);
  font-size: 11.5px;
}

.data-path {
  color: var(--text-2) !important;
  font-size: 11px !important;
}

.about {
  margin: 8px 0 0;
  color: var(--text-2);
  font-size: 12.5px;
  line-height: 1.8;
}

.about-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 14px;
}

@media (max-width: 620px) {
  .setting-row {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
  }

  .rate-control {
    width: 100%;
  }

  .rate-control input[type="range"] {
    flex: 1;
    width: auto;
  }
}
</style>
