<script setup lang="ts">
import { Clock3 } from 'lucide-vue-next'
import { RouterLink, RouterView } from 'vue-router'
</script>

<template>
  <div class="app-shell">
    <header class="topbar no-print">
      <RouterLink to="/" class="brand">
        <span class="brand-mark"><Clock3 :size="18" /></span>
        <span class="brand-text">
          <strong>六级精读</strong>
          <small>Midnight Study</small>
        </span>
      </RouterLink>

      <nav class="nav">
        <RouterLink to="/" class="nav-link" exact-active-class="is-exact">文章</RouterLink>
        <RouterLink to="/translation" class="nav-link">翻译知识点</RouterLink>
        <RouterLink to="/essay" class="nav-link">作文模板</RouterLink>
        <RouterLink to="/vocab" class="nav-link">词汇本</RouterLink>
        <RouterLink to="/review" class="nav-link">今日复习</RouterLink>
        <RouterLink to="/settings" class="nav-link">设置</RouterLink>
      </nav>
    </header>

    <main class="page">
      <RouterView v-slot="{ Component }">
        <Transition name="page" mode="out-in">
          <component :is="Component" />
        </Transition>
      </RouterView>
    </main>
  </div>
</template>
