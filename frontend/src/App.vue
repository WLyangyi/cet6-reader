<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import {
  BookOpen,
  Clock3,
  Ellipsis,
  FilePenLine,
  House,
  Languages,
  PenLine,
  Settings,
  Sparkles,
  X,
} from 'lucide-vue-next'
import { RouterLink, RouterView, useRoute } from 'vue-router'

const route = useRoute()
const moreOpen = ref(false)

const mainNav = [
  { to: '/', label: '文章', icon: House },
  { to: '/translation', label: '翻译', icon: Languages },
  { to: '/essay', label: '作文', icon: PenLine },
  { to: '/vocab', label: '词汇', icon: BookOpen },
  { to: '/review', label: '复习', icon: Sparkles },
]

const moreNav = [
  { to: '/writing', label: '范文库', icon: FilePenLine },
  { to: '/settings', label: '设置', icon: Settings },
]

// 顶栏 / 底栏高亮：详情页也归入所属模块。
const activeTop = computed(() => {
  const p = route.path
  if (p === '/' || p.startsWith('/article')) return '/'
  if (p.startsWith('/translation')) return '/translation'
  if (p.startsWith('/essay')) return '/essay'
  if (p.startsWith('/writing')) return '/writing'
  if (p.startsWith('/vocab')) return '/vocab'
  if (p.startsWith('/review')) return '/review'
  if (p.startsWith('/settings')) return '/settings'
  return ''
})

const isMoreActive = computed(() => moreNav.some((item) => activeTop.value === item.to))

function closeMore() {
  moreOpen.value = false
}

function onKey(event: KeyboardEvent) {
  if (event.key === 'Escape') closeMore()
}

onMounted(() => window.addEventListener('keydown', onKey))
onUnmounted(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <div class="app-shell">
    <header class="topbar no-print">
      <RouterLink to="/" class="brand" @click="closeMore">
        <span class="brand-mark"><Clock3 :size="18" /></span>
        <span class="brand-text">
          <strong>六级精读</strong>
          <small>Midnight Study</small>
        </span>
      </RouterLink>

      <!-- 桌面端导航 -->
      <nav class="nav desktop-nav">
        <RouterLink to="/" class="nav-link" :class="{ 'is-exact': activeTop === '/' }">文章</RouterLink>
        <RouterLink to="/translation" class="nav-link" :class="{ 'is-exact': activeTop === '/translation' }">翻译知识点</RouterLink>
        <RouterLink to="/essay" class="nav-link" :class="{ 'is-exact': activeTop === '/essay' }">作文模板</RouterLink>
        <RouterLink to="/writing" class="nav-link" :class="{ 'is-exact': activeTop === '/writing' }">范文库</RouterLink>
        <RouterLink to="/vocab" class="nav-link" :class="{ 'is-exact': activeTop === '/vocab' }">词汇本</RouterLink>
        <RouterLink to="/review" class="nav-link" :class="{ 'is-exact': activeTop === '/review' }">今日复习</RouterLink>
        <RouterLink to="/settings" class="nav-link" :class="{ 'is-exact': activeTop === '/settings' }">设置</RouterLink>
      </nav>

      <!-- 移动端顶栏「更多」按钮 -->
      <button
        class="icon-btn more-trigger no-print"
        type="button"
        :aria-expanded="moreOpen"
        aria-label="更多入口"
        @click="moreOpen = !moreOpen"
      >
        <X v-if="moreOpen" :size="20" />
        <Ellipsis v-else :size="20" />
      </button>
    </header>

    <!-- 移动端「更多」抽屉 -->
    <Transition name="menu">
      <div v-if="moreOpen" class="more-sheet no-print" @click.self="closeMore">
        <div class="more-panel">
          <p class="more-title">更多</p>
          <RouterLink
            v-for="item in moreNav"
            :key="item.to"
            :to="item.to"
            class="more-item"
            :class="{ 'is-on': activeTop === item.to }"
            @click="closeMore"
          >
            <component :is="item.icon" :size="18" />
            <span>{{ item.label }}</span>
          </RouterLink>
        </div>
      </div>
    </Transition>

    <main class="page">
      <RouterView v-slot="{ Component }">
        <Transition name="page" mode="out-in">
          <component :is="Component" />
        </Transition>
      </RouterView>
    </main>

    <!-- 移动端底部标签栏 -->
    <nav class="tabbar no-print" aria-label="主导航">
      <RouterLink
        v-for="item in mainNav"
        :key="item.to"
        :to="item.to"
        class="tab-item"
        :class="{ 'is-on': activeTop === item.to }"
        @click="closeMore"
      >
        <component :is="item.icon" :size="21" :stroke-width="activeTop === item.to ? 2.3 : 1.8" />
        <span>{{ item.label }}</span>
      </RouterLink>
      <button class="tab-item" type="button" :class="{ 'is-on': isMoreActive }" @click="moreOpen = !moreOpen">
        <Ellipsis :size="21" :stroke-width="isMoreActive ? 2.3 : 1.8" />
        <span>更多</span>
      </button>
    </nav>
  </div>
</template>
