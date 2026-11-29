import { onBeforeUnmount, ref } from 'vue'
import { useSettingsStore } from '../stores/settings'

const speaking = ref(false)
let voices: SpeechSynthesisVoice[] = []

function loadVoices(): void {
  if (!('speechSynthesis' in window)) return
  voices = window.speechSynthesis.getVoices()
}

export function useSpeech() {
  const settings = useSettingsStore()

  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    loadVoices()
    window.speechSynthesis.onvoiceschanged = loadVoices
  }

  function stop(): void {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel()
      speaking.value = false
    }
  }

  function speak(text: string): void {
    if (!('speechSynthesis' in window)) return
    stop()
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'en-US'
    utterance.rate = settings.speechRate

    const preferred =
      voices.find(
        (voice) =>
          voice.lang.startsWith('en') &&
          /natural|aria|jenny|guy|samantha|daniel/i.test(voice.name),
      ) ?? voices.find((voice) => voice.lang.startsWith('en'))

    if (preferred) utterance.voice = preferred
    utterance.onstart = () => {
      speaking.value = true
    }
    utterance.onend = () => {
      speaking.value = false
    }
    utterance.onerror = () => {
      speaking.value = false
    }
    window.speechSynthesis.speak(utterance)
  }

  onBeforeUnmount(stop)

  return { speak, stop, speaking }
}
