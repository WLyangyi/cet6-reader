import { createApp } from 'vue'
import { createPinia } from 'pinia'
import '@fontsource-variable/fraunces'
import '@fontsource-variable/inter'
import './styles/tokens.css'
import './styles/base.css'
import './styles/print.css'
import App from './App.vue'
import { router } from './router'

createApp(App).use(createPinia()).use(router).mount('#app')

// 注册 PWA Service Worker（仅生产环境、浏览器支持时）
if (
  import.meta.env.PROD &&
  'serviceWorker' in navigator &&
  window.matchMedia('(min-width: 1px)').matches // 排除极少数无 DOM 的环境
) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {
      // 注册失败不影响正常使用
    })
  })
}
