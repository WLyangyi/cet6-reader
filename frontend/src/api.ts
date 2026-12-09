export interface Sentence {
  id: string
  text: string
  translation: string
}

export interface Paragraph {
  id: string
  sentences: Sentence[]
}

export interface Annotation {
  id: string
  sentenceId: string
  kind: string
  title: string
  body: string
  example?: string | null
}

export interface ExpansionItem {
  term: string
  pos?: string | null
  meaningEn: string
  zhHint?: string | null
  note?: string | null
}

export interface ExpansionGroup {
  kind: string
  title: string
  items: ExpansionItem[]
}

export interface VocabularyEntry {
  id: string
  term: string
  type: string
  pos?: string | null
  ipa?: string | null
  surfaceForms?: string[]
  meaningInContext: string
  zhHint?: string | null
  collocation?: string | null
  example?: string | null
  sentenceId: string
  isCore?: boolean
  note?: string | null
  expansionGroups?: ExpansionGroup[]
}

export interface ReadingCheck {
  id: string
  statement: string
  answer: boolean
  evidenceSentenceId: string
  explanation: string
}

export interface FillIn {
  id: string
  prompt: string
  answer: string
  acceptedAnswers: string[]
  wordId: string
  evidenceSentenceId: string
  explanation: string
}

export interface Exercises {
  readingCheck: ReadingCheck[]
  vocabularyInContext: FillIn[]
  wordBank: string[]
}

export interface ReadingOption {
  label: string
  text: string
  textZh?: string | null
}

export interface QuestionWordCard {
  term: string
  surfaceForms?: string[]
  pos?: string | null
  ipa?: string | null
  meaningInContext: string
  zhHint?: string | null
  collocation?: string | null
  example?: string | null
  note?: string | null
  expansionGroups?: ExpansionGroup[]
}

export interface ReadingQuestion {
  id: string
  number?: number | null
  stem: string
  stemZh?: string | null
  options: ReadingOption[]
  answer: string
  explanation: string
  sourceSentenceIds?: string[]
  wordCards?: QuestionWordCard[]
}

export interface Article {
  schemaVersion: number
  id: string
  title: string
  titleZh?: string | null
  source?: string | null
  difficulty: string
  wordCount: number
  tags: string[]
  paragraphs: Paragraph[]
  annotations: Annotation[]
  vocabulary: VocabularyEntry[]
  readingQuestions?: ReadingQuestion[]
  exercises: Exercises
  sentenceCount?: number
}

export interface Progress {
  article_id: string
  last_sentence_id: string | null
  viewed_count: number
  viewed_ids: string[]
  updated_at: string | null
}

export interface Score {
  article_id: string
  best_correct: number
  best_total: number
  attempts: number
  updated_at: string | null
}

export interface VocabState {
  term_key: string
  starred: boolean
  mastered: boolean
  seen_count: number
  correct_count: number
  last_seen_at: string | null
}

export interface ArticleSummary {
  id: string
  title: string
  titleZh?: string | null
  source?: string | null
  difficulty: string
  wordCount: number
  tags: string[]
  sentenceCount: number
  vocabularyCount: number
  annotationCount: number
  readingQuestionCount?: number
  serial: number
  addedAt?: string | null
  score: Score
  progress: Progress
}

export interface ArticlePayload extends Article {
  progress: Progress
  score: Score
  vocabState: Record<string, VocabState>
}

export interface VocabSource {
  article_id: string
  article_title: string
  article_title_zh?: string | null
  sentence_id: string
  meaning_in_context: string
  zh_hint?: string | null
  collocation?: string | null
  example?: string | null
  note?: string | null
  is_core?: boolean
  expansion_groups: ExpansionGroup[]
}

export interface AggregatedVocab {
  term_key: string
  term: string
  type: string
  ipa?: string | null
  sources: VocabSource[]
  state: VocabState
}

export interface ReviewItem {
  term_key: string
  term: string
  type: string
  ipa?: string | null
  meaning_in_context: string
  zh_hint?: string | null
  article_id: string
  article_title: string
  article_title_zh?: string | null
  origin?: 'article' | 'translation'
  sentence_id?: string | null
  sentence_text?: string | null
  sentence_zh?: string | null
  topic_id?: string | null
  example_id?: string | null
  starred: boolean
  last_seen_at: string | null
}

export interface UpgradeNote {
  original: string
  upgraded: string
  note: string
}

export interface EssayOption {
  id: string
  label: string
  connective: string
  original: string
  upgraded: string
  upgrades: UpgradeNote[]
  note?: string | null
}

export interface EssaySection {
  id: string
  name: string
  role: string
  hint: string
  template: string
  original?: string | null
  upgrades: UpgradeNote[]
  options: EssayOption[]
  tips: string[]
}

export interface EssayPlaceholder {
  token: string
  meaning: string
  examples: string[]
}

export interface EssayUpgradeEntry {
  original: string
  upgraded: string
  note: string
}

export interface Essay {
  schemaVersion: number
  id: string
  category: string
  title: string
  pattern: string
  summary: string
  source?: string | null
  wordRange?: string | null
  keyword: string
  sections: EssaySection[]
  placeholders: EssayPlaceholder[]
  vocabUpgrades: EssayUpgradeEntry[]
  patternUpgrades: EssayUpgradeEntry[]
  sampleEssay: string
  notes: string[]
}

export interface EssaySummary {
  id: string
  category: string
  title: string
  pattern: string
  summary: string
  wordRange?: string | null
  keyword: string
  sectionCount: number
  optionCount: number
  placeholderCount: number
  addedAt?: string | null
}

export interface SampleSentence {
  id: string
  en: string
  zh: string
  source: string
  note?: string | null
}

export interface SampleParagraph {
  id: string
  name: string
  role: string
  sentences: SampleSentence[]
}

export interface EssaySample {
  schemaVersion: number
  id: string
  category: string
  title: string
  topic: string
  directions: string
  directionsZh: string
  givenSentence: string
  givenSentenceZh: string
  source?: string | null
  templateId?: string | null
  wordCount: number
  wordRange: string
  optionsUsed: string[]
  paragraphs: SampleParagraph[]
  fullText: string
  notes: string[]
}

export interface EssaySampleSummary {
  id: string
  category: string
  title: string
  topic: string
  source?: string | null
  templateId?: string | null
  wordCount: number
  wordRange: string
  optionsUsed: string[]
  paragraphCount: number
  sentenceCount: number
  addedAt?: string | null
}

export interface Health {
  ok: boolean
  articles: number
  content_errors: string[]
  translations?: number
  translation_errors?: string[]
  essays?: number
  essay_errors?: string[]
  essaySamples?: number
  essay_sample_errors?: string[]
}

export interface ExportPayload {
  version: number
  exported_at: string
  state: Record<string, unknown>
}

const JSON_HEADERS = { 'Content-Type': 'application/json' }

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init)
  if (!response.ok) {
    const detail = await response.text().catch(() => '')
    throw new Error(`${response.status} ${response.statusText}${detail ? `: ${detail}` : ''}`)
  }
  return response.json() as Promise<T>
}

function jsonInit(method: string, body?: unknown): RequestInit {
  return {
    method,
    headers: JSON_HEADERS,
    body: body === undefined ? undefined : JSON.stringify(body),
  }
}

export const api = {
  health: () => request<Health>('/api/health'),

  listEssays: () =>
    request<{ items: EssaySummary[]; errors: string[] }>('/api/essays'),

  getEssay: (id: string) =>
    request<Essay>(`/api/essays/${encodeURIComponent(id)}`),

  listEssaySamples: () =>
    request<{ items: EssaySampleSummary[]; errors: string[] }>('/api/essay-samples'),

  getEssaySample: (id: string) =>
    request<EssaySample>(`/api/essay-samples/${encodeURIComponent(id)}`),

  listTranslations: () =>
    request<{ items: TranslationTopicSummary[]; errors: string[] }>('/api/translations'),

  getTranslationTopic: (id: string) =>
    request<TranslationTopicPayload>(`/api/translations/${encodeURIComponent(id)}`),

  listArticles: () => request<{ items: ArticleSummary[]; errors: string[] }>('/api/articles'),

  getArticle: (id: string) =>
    request<ArticlePayload>(`/api/articles/${encodeURIComponent(id)}`),

  reloadArticles: () =>
    request<{ ok: boolean; errors: string[]; count: number }>('/api/articles/reload', {
      method: 'POST',
    }),

  saveProgress: (
    id: string,
    body: { last_sentence_id: string | null; viewed_count: number; viewed_ids: string[] },
  ) => request<Progress>(`/api/progress/${encodeURIComponent(id)}`, jsonInit('PUT', body)),

  getScore: (id: string) => request<Score>(`/api/scores/${encodeURIComponent(id)}`),

  saveScore: (id: string, body: { correct: number; total: number }) =>
    request<Score>(`/api/scores/${encodeURIComponent(id)}`, jsonInit('POST', body)),

  listVocab: () => request<{ items: AggregatedVocab[] }>('/api/vocab'),

  setVocabState: (body: { term_key: string; starred?: boolean; mastered?: boolean }) =>
    request<VocabState>('/api/vocab', jsonInit('PUT', body)),

  getReview: (limit = 15) =>
    request<{ items: ReviewItem[]; total: number }>(`/api/review?limit=${limit}`),

  postReview: (body: { term_key: string; result: boolean }) =>
    request<VocabState>('/api/review', jsonInit('POST', body)),

  exportState: () => request<ExportPayload>('/api/export'),

  importState: (state: Record<string, unknown>) =>
    request<{ ok: boolean }>('/api/import', jsonInit('POST', { version: 1, state })),
}

export interface TranslationWordCard {
  term: string
  pos?: string | null
  ipa?: string | null
  surfaceForms?: string[]
  meaningInContext: string
  zhHint?: string | null
  collocation?: string | null
  example?: string | null
  note?: string | null
  tier: string
  frequency?: number | null
  expansionGroups?: ExpansionGroup[]
}

export interface BreakdownStep {
  chunk: string
  en?: string | null
  note?: string | null
}

export interface ExampleSentence {
  id: string
  zh: string
  reference: string
  focus?: string | null
  note?: string | null
  wordCards: TranslationWordCard[]
}

export interface TranslationExample {
  id: string
  title?: string | null
  sourceZh?: string | null
  image?: string | null
  sentences: ExampleSentence[]
  breakdown: BreakdownStep[]
  pitfalls: string[]
  tags: string[]
}

export interface TranslationTopic {
  schemaVersion: number
  id: string
  category: string
  title: string
  pattern?: string | null
  image?: string | null
  rule: string
  pitfalls: string[]
  examples: TranslationExample[]
}

export interface TranslationTopicSummary {
  id: string
  category: string
  title: string
  pattern?: string | null
  rule: string
  pitfallCount: number
  exampleCount: number
  wordCardCount: number
  addedAt?: string | null
}

export interface TranslationTopicPayload {
  topic: TranslationTopic
  vocabState: Record<string, VocabState>
}

export interface VocabSource {
  origin?: string | null
  topic_id?: string | null
  topic_title?: string | null
  example_id?: string | null
  example_title?: string | null
  source_zh?: string | null
  reference?: string | null
  tier?: string | null
  frequency?: number | null
  category?: string | null
  example?: string | null
}
