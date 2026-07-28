export interface KnowledgeCard {
  id: string
  icon: string
  title: Record<string, string>
  subtitle: Record<string, string>
  content: Record<string, string>
}

export interface TimelineEvent {
  year: string
  title: Record<string, string>
  content: Record<string, string>
}

export interface ProcessStep {
  step: number
  title: Record<string, string>
  content: Record<string, string>
}
