import { createRouter, createWebHashHistory } from 'vue-router'
import HomeView from './views/HomeView.vue'
import ReaderView from './views/ReaderView.vue'
import ExercisesView from './views/ExercisesView.vue'
import VocabBookView from './views/VocabBookView.vue'
import ReviewView from './views/ReviewView.vue'
import SettingsView from './views/SettingsView.vue'
import TranslationView from './views/TranslationView.vue'
import TranslationTopicView from './views/TranslationTopicView.vue'
import EssayView from './views/EssayView.vue'
import EssayDetailView from './views/EssayDetailView.vue'
import WritingView from './views/WritingView.vue'
import WritingDetailView from './views/WritingDetailView.vue'

export const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/article/:id/read', name: 'reader', component: ReaderView },
    { path: '/article/:id/practice', name: 'practice', component: ExercisesView },
    { path: '/translation', name: 'translation', component: TranslationView },
    { path: '/translation/:id', name: 'translation-topic', component: TranslationTopicView },
    { path: '/essay', name: 'essay', component: EssayView },
    { path: '/essay/:id', name: 'essay-detail', component: EssayDetailView },
    { path: '/writing', name: 'writing', component: WritingView },
    { path: '/writing/:id', name: 'writing-detail', component: WritingDetailView },
    { path: '/vocab', name: 'vocab', component: VocabBookView },
    { path: '/review', name: 'review', component: ReviewView },
    { path: '/settings', name: 'settings', component: SettingsView },
  ],
  scrollBehavior() {
    return { top: 0 }
  },
})
