import { onBeforeUnmount, onMounted, watch, type Ref } from 'vue'

interface MarginNotesOptions {
  laneRef: Ref<HTMLElement | null>
  articleRef: Ref<HTMLElement | null>
  getSentenceElement: (sentenceId: string) => HTMLElement | null
  layoutKey: Ref<string | number>
}

export function useMarginNotes(options: MarginNotesOptions) {
  let frame = 0
  let observer: ResizeObserver | null = null

  function schedule(): void {
    cancelAnimationFrame(frame)
    frame = requestAnimationFrame(layout)
  }

  function layout(): void {
    const lane = options.laneRef.value
    const article = options.articleRef.value
    if (!lane) return

    const groups = Array.from(lane.querySelectorAll<HTMLElement>('.note-group'))
    if (groups.length === 0) {
      lane.style.height = article ? `${article.offsetHeight}px` : ''
      return
    }

    const laneTop = lane.getBoundingClientRect().top
    let cursor = 0

    for (const group of groups) {
      const sentenceId = group.dataset.sentenceId ?? ''
      const sentence = options.getSentenceElement(sentenceId)
      if (!sentence) {
        group.style.transform = 'translateY(0px)'
        continue
      }
      const sentenceTop = sentence.getBoundingClientRect().top - laneTop
      const top = Math.max(sentenceTop, cursor)
      group.style.transform = `translateY(${top}px)`
      cursor = top + group.offsetHeight + 16
    }

    const articleHeight = article?.offsetHeight ?? 0
    lane.style.height = `${Math.max(cursor, articleHeight)}px`
  }

  onMounted(() => {
    schedule()
    window.addEventListener('resize', schedule)
    document.fonts?.ready.then(schedule).catch(() => undefined)

    if ('ResizeObserver' in window) {
      observer = new ResizeObserver(() => schedule())
      if (options.articleRef.value) observer.observe(options.articleRef.value)
      if (options.laneRef.value) observer.observe(options.laneRef.value)
    }
  })

  watch(options.layoutKey, schedule, { flush: 'post' })

  onBeforeUnmount(() => {
    cancelAnimationFrame(frame)
    window.removeEventListener('resize', schedule)
    observer?.disconnect()
  })

  return { schedule, layout }
}
