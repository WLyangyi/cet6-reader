export function termKey(term: string): string {
  return term.trim().toLowerCase().replace(/\s+/g, ' ')
}

export function normalizeAnswer(value: string): string {
  return value.trim().toLowerCase().replace(/\s+/g, ' ')
}

export function percent(value: number, total: number): number {
  return total > 0 ? Math.round((value / total) * 100) : 0
}

export function downloadJson(filename: string, data: unknown): void {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  document.body.appendChild(anchor)
  anchor.click()
  anchor.remove()
  URL.revokeObjectURL(url)
}

const KIND_LABELS: Record<string, string> = {
  theme: '主题词群',
  root: '词根',
  form: '词形',
  confusable: '易混',
  collocation: '搭配',
  synonym: '近义',
  antonym: '反义',
  contrast: '辨析',
}

export function kindLabel(kind: string): string {
  return KIND_LABELS[kind] ?? kind
}

const ANNOTATION_LABELS: Record<string, string> = {
  grammar: '语法',
  vocabulary: '词汇',
  cohesion: '衔接',
  'exam-tip': '考点',
  writing: '写作',
}

export function annotationKindLabel(kind: string): string {
  return ANNOTATION_LABELS[kind] ?? kind
}
