<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, Eye, EyeOff, Image as ImageIcon, Languages, Sparkles } from 'lucide-vue-next'
import { useTranslationStore } from '../stores/translation'
import TranslationExampleCard from '../components/TranslationExampleCard.vue'

const route = useRoute()
const store = useTranslationStore()
const showTopicImage = ref(false)

const topicId = computed(() => String(route.params.id ?? ''))
const topic = computed(() => store.topic)
const wordCardCount = computed(() =>
  topic.value?.examples.reduce(
    (sum, example) => sum + example.sentences.reduce((n, s) => n + s.wordCards.length, 0),
    0,
  ) ?? 0,
)

async function load(): Promise<void> {
  if (!topicId.value) return
  await store.load(topicId.value)
  const target = route.query.example
  if (typeof target === 'string' && target) {
    store.revealExample(target)
    await nextTick()
    const element = document.querySelector(`[data-example-id="${target}"]`)
    element?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }
}

onMounted(load)
watch(topicId, () => void load())
</script>

<template>
  <div class="tt-page">
    <div class="tt-back-row">
      <RouterLink v-if="route.query.from === 'review'" to="/review" class="back-link">
        <ArrowLeft :size="14" /> 返回今日复习
      </RouterLink>
      <RouterLink to="/translation" class="back-link">
        <ArrowLeft :size="14" /> 返回知识点目录
      </RouterLink>
    </div>

    <div v-if="store.loading" class="tt-state">正在加载知识点…</div>
    <div v-else-if="store.error" class="error-box">{{ store.error }}</div>

    <template v-else-if="topic">
      <header class="tt-head">
        <div class="tt-head-top">
          <span class="tt-category">{{ topic.category }}</span>
          <span class="tt-count"><Languages :size="13" /> {{ topic.examples.length }} 道例题 · {{ wordCardCount }} 张词卡</span>
        </div>
        <h1 class="display">{{ topic.title }}</h1>
        <p v-if="topic.pattern" class="tt-pattern">{{ topic.pattern }}</p>
        <p class="tt-rule">{{ topic.rule }}</p>

        <div v-if="topic.pitfalls.length" class="tt-pitfalls">
          <p class="tt-label"><Sparkles :size="13" /> 通用易错点</p>
          <ul>
            <li v-for="(pitfall, index) in topic.pitfalls" :key="index">{{ pitfall }}</li>
          </ul>
        </div>

        <div v-if="topic.image" class="tt-slide">
          <button type="button" class="text-btn slide-btn" @click="showTopicImage = !showTopicImage">
            <ImageIcon :size="13" />
            {{ showTopicImage ? '收起课件原图' : '查看课件原图（知识点页）' }}
          </button>
          <img v-if="showTopicImage" :src="topic.image" :alt="`${topic.title} 课件原图`" />
        </div>
      </header>

      <div class="tt-toolbar">
        <p class="tt-hint">点例题展开译文，点译文中带下划线的词看知识卡片，再点一次全部收回。</p>
        <button type="button" class="btn btn-sm" @click="store.toggleAll()">
          <EyeOff v-if="store.showAll" :size="13" />
          <Eye v-else :size="13" />
          {{ store.showAll ? '收起全部译文' : '显示全部译文' }}
        </button>
      </div>

      <div v-if="topic.examples.length" class="tt-examples">
        <TranslationExampleCard
          v-for="(example, index) in topic.examples"
          :key="example.id"
          :example="example"
          :index="index"
        />
      </div>
      <div v-else class="empty-state card">
        <p>这个知识点还没有例题，等题目图片发来后我会补上。</p>
      </div>

      <p class="tt-footnote">
        词卡可星标 / 标记掌握，状态与词汇本、今日复习共用；词汇本里会显示「翻译 · {{ topic.title }}」出处并可跳回对应例题。
      </p>
    </template>
  </div>
</template>

<style scoped>
.tt-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.tt-back-row {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  width: fit-content;
  font-size: 12px;
  color: var(--muted);
  text-decoration: none;
}

.back-link:hover {
  color: var(--accent);
}

.tt-state {
  padding: 40px 0;
  color: var(--muted);
  font-size: 13px;
}

.error-box {
  padding: 12px 14px;
  border: 1px solid rgba(255, 122, 138, 0.3);
  border-radius: 10px;
  background: rgba(255, 122, 138, 0.07);
  color: var(--danger);
  font-size: 12px;
}

.tt-head {
  padding: 24px 26px 26px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: linear-gradient(180deg, rgba(16, 29, 48, 0.7), rgba(10, 18, 31, 0.45));
}

.tt-head-top {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.tt-category {
  padding: 3px 10px;
  border-radius: 999px;
  background: rgba(62, 224, 198, 0.1);
  color: var(--accent);
  font-size: 11px;
}

.tt-count {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  color: var(--muted);
}

.tt-head h1 {
  margin: 14px 0 0;
  font-size: clamp(24px, 3vw, 34px);
  line-height: 1.25;
}

.tt-pattern {
  margin: 12px 0 0;
  font-family: var(--font-mono);
  font-size: 13px;
  line-height: 1.6;
  color: var(--accent-2);
}

.tt-rule {
  margin: 12px 0 0;
  max-width: 72ch;
  font-size: 13px;
  line-height: 1.85;
  color: var(--text-2);
}

.tt-pitfalls {
  margin-top: 18px;
  padding: 14px 16px;
  border-left: 2px solid rgba(246, 180, 92, 0.55);
  border-radius: 0 10px 10px 0;
  background: rgba(246, 180, 92, 0.06);
}

.tt-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin: 0;
  font-size: 11px;
  font-weight: 700;
  color: var(--warm);
}

.tt-pitfalls ul {
  margin: 9px 0 0;
  padding-left: 18px;
  font-size: 12px;
  line-height: 1.8;
  color: var(--text-2);
}

.tt-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}

.tt-hint {
  margin: 0;
  font-size: 11.5px;
  line-height: 1.7;
  color: var(--muted);
}

.tt-examples {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.empty-state {
  padding: 32px 24px;
  text-align: center;
  font-size: 12.5px;
  color: var(--muted);
}

.tt-slide {
  margin-top: 16px;
}

.slide-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
}

.tt-slide img {
  display: block;
  max-width: 100%;
  margin-top: 10px;
  border: 1px solid var(--line);
  border-radius: 10px;
}

.tt-footnote {
  margin: 4px 0 0;
  font-size: 11px;
  line-height: 1.7;
  color: var(--muted);
}

@media (max-width: 620px) {
  .tt-head {
    padding: 20px 18px;
  }
}
</style>
