import type {
  HudEvent,
  Snapshot,
  Note,
  Reply,
  Weather,
  Voice,
  Vision,
  Tool,
  ToolArgs,
} from '../shared/protocol'
export type Link = {
  state: 'online' | 'starting' | 'connecting' | 'error'
  message?: string
}
export type Status = {
  model: string
  city: string
  wake_phrase: string
  voice: Voice['state']
  voice_ready: boolean
  tools: Tool[]
  latest: Snapshot
  busy: boolean
}
export type Model = { state: 'ready' | 'offline' | 'missing'; model: string }
type Confirm = { app: string; approval_id: string; expires_in: number }
type Responses = {
  status: Status
  model: Model
  chat: Reply
  voice: { requested: string }
  vision: Vision
  weather: Weather
  open: { target: string }
  close: Confirm
  media: { requested: string }
  save: { id: number }
  recall: { memories: Note[] }
  forget: { deleted: number }
  reminders: Note[]
  ack: { acknowledged: number }
  decision: { app: string }
}
type Args = {
  status: undefined
  model: undefined
  chat: { text: string }
  voice: { action: string }
  vision: { enabled?: boolean; mode?: Vision['mode'] }
  weather: ToolArgs['get_weather']
  open: ToolArgs['open_app']
  close: ToolArgs['close_app']
  media: ToolArgs['control_media']
  save: ToolArgs['save_memory']
  recall: ToolArgs['recall_memory']
  forget: { id: number }
  reminders: undefined
  ack: { id: number }
  decision: { id: string; approve: boolean }
}
declare global {
  interface Window {
    jarvis: {
      request<K extends keyof Responses>(
        op: K,
        ...args: Args[K] extends undefined ? [] : [Args[K]]
      ): Promise<Responses[K]>
      events: (fn: (event: HudEvent) => void) => () => void
      link: (fn: (link: Link) => void) => () => void
      window: (
        op: 'ready' | 'minimize' | 'maximize' | 'fullscreen' | 'quit' | 'retry',
      ) => void
    }
  }
}
export const api = window.jarvis
