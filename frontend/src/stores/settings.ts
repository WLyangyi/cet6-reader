import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

const ZH_HINTS_KEY = 'cet6.zhHints'
const SPEECH_RATE_KEY = 'cet6.speechRate'

export const useSettingsStore = defineStore('settings', () => {
  const zhHints = ref(localStorage.getItem(ZH_HINTS_KEY) !== '0')
  const speechRate = ref(Number(localStorage.getItem(SPEECH_RATE_KEY) ?? '0.9'))

  watch(zhHints, (value) => localStorage.setItem(ZH_HINTS_KEY, value ? '1' : '0'))
  watch(speechRate, (value) => localStorage.setItem(SPEECH_RATE_KEY, String(value)))

  return { zhHints, speechRate }
})
