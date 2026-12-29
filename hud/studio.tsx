import { useEffect, useState, useRef } from 'react'
import {
  Timer,
  CalendarClock,
  Zap,
  Search,
  ArrowUpRight,
  ChevronRight,
  Clock3,
  NotebookPen,
  Sun,
  Check,
  Clipboard,
  X,
  Focus,
  BrainCircuit,
} from 'lucide-react'
import { api, type Mode } from './bridge'
import type { Note, Reply } from '../shared/protocol'
import { Panel } from './widgets'
import './studio.css'

function useNow() {
  const [now, tick] = useState(Date.now)
  useEffect(() => {
    const t = setInterval(() => tick(Date.now()), 1000)
    return () => clearInterval(t)
  }, [])
  return now
}
function countdown(ts: number) {
  const s = Math.max(0, Math.ceil(ts / 1000))
  if (s >= 86400)
    return Math.floor(s / 86400) + 'd ' + Math.floor((s % 86400) / 3600) + 'h'
  return [Math.floor(s / 3600), Math.floor((s % 3600) / 60), s % 60]
    .slice(s >= 3600 ? 0 : 1)
    .map((n) => String(n).padStart(2, '0'))
    .join(':')
}
function stamp(n: Note) {
  return Date.parse(n.due_at!)
}
type Failure = (error: unknown) => void
export function useAgenda(online: boolean, version: number, fail: Failure) {
  const [items, set] = useState<Note[]>([])
  useEffect(() => {
    if (!online) {
      set([])
      return
    }
    let active = true
    api
      .request('agenda')
      .then((r) => {
        if (active) set(r)
      })
      .catch((e) => {
        if (active) fail(e)
      })
    return () => {
      active = false
    }
  }, [online, version])
  return items
}
const profiles = {
  auto: 'Full tools and balanced answers',
  sprint: 'Short chat without model tools. Direct skills stay available.',
  depth: 'More space for detailed explanations',
}
export function Profile({
  mode,
  choose,
  locked,
}: {
  mode: Mode
  choose: (mode: Mode) => void
  locked: boolean
}) {
  return (
    <label className="profile" title={profiles[mode]}>
      {mode === 'depth' ? <BrainCircuit size={16} /> : <Zap size={15} />}
      <select
        aria-label="Reply mode"
        disabled={locked}
        value={mode}
        onChange={(e) => choose(e.target.value as Mode)}
      >
        <option value="auto">Auto</option>
        <option value="sprint">Sprint</option>
        <option value="depth">Depth</option>
      </select>
    </label>
  )
}
export function OverviewTools({
  items,
  go,
  prepare,
  run,
  disabled,
}: {
  items: Note[]
  go: () => void
  prepare: (s: string) => void
  run: (s: string) => void
  disabled: boolean
}) {
  const now = useNow()
  const next = items[0]
  return (
    <>
      <button
        className={'nextTimer ' + (next ? 'live' : '')}
        onClick={go}
        title={next?.text || 'Start a timer'}
      >
        <Timer size={16} />
        {next
          ? stamp(next) <= now
            ? 'Due now'
            : countdown(stamp(next) - now)
          : 'Focus'}
      </button>
      <div className="shortcuts">
        <button disabled={disabled} onClick={() => run('Briefing')}>
          <Sun />
          Briefing
        </button>
        <button onClick={() => prepare('Take a note ')}>
          <NotebookPen />
          Note
        </button>
        <button onClick={() => prepare('Remind me in 10 minutes to ')}>
          <CalendarClock />
          Remind
        </button>
        <button onClick={() => prepare('Search YouTube for ')}>
          <Search />
          YouTube
        </button>
      </div>
    </>
  )
}

export function Planner({
  items,
  fail,
  refresh,
  enabled,
}: {
  items: Note[]
  fail: Failure
  refresh: () => void
  enabled: boolean
}) {
  const now = useNow()
  const [name, label] = useState(''),
    [duration, minutes] = useState('25'),
    [pending, wait] = useState(false),
    [removing, confirm] = useState<number>()
  const next = items[0]
  const left = next ? stamp(next) - now : 0
  const portion = next
    ? Math.min(
        1,
        Math.max(
          0,
          left / Math.max(1, stamp(next) - Date.parse(next.created_at)),
        ),
      )
    : 1
  async function perform(op: () => Promise<unknown>) {
    if (pending) return
    wait(true)
    try {
      await op()
      confirm(undefined)
      refresh()
    } catch (e) {
      fail(e)
    } finally {
      wait(false)
    }
  }
  const disabled = !enabled || pending
  function start(min: number, text: string) {
    perform(async () => {
      await api.request('save', {
        text,
        due_at: new Date(Date.now() + min * 60000).toISOString(),
      })
      label('')
    })
  }
  return (
    <Panel
      cls="workspace"
      title="Planner"
      icon={CalendarClock}
      actions={
        <small>
          {items.length === 50 ? 'First 50' : items.length + ' pending'}
        </small>
      }
    >
      <div className="work-scroll planner">
        <div className="timerBlock">
          <div className="dial">
            <svg viewBox="0 0 108 108" aria-hidden="true">
              <circle r="48" cx="54" cy="54" />
              <circle
                r="48"
                cx="54"
                cy="54"
                pathLength="100"
                strokeDasharray={portion * 100 + ' 100'}
              />
            </svg>
            <b>
              {next ? left <= 0 ? 'Due' : countdown(left) : <Focus size={38} />}
            </b>
          </div>
          <div className="timerCopy">
            <small>{next ? 'NEXT REMINDER' : 'FOCUS TIMER'}</small>
            <h2>{next?.text || 'Make time for deep work'}</h2>
            <div className="preset">
              {(
                [
                  ['Focus', 25],
                  ['Break', 5],
                  ['Deep work', 50],
                ] as const
              ).map(([s, m]) => (
                <button
                  key={m}
                  disabled={disabled}
                  title={'Start ' + s + ' for ' + m + ' minutes'}
                  onClick={() => start(m, s + ' complete')}
                >
                  {s} · {m}m
                </button>
              ))}
            </div>
          </div>
        </div>
        <h3>Custom reminder</h3>
        <form
          onSubmit={(e) => {
            e.preventDefault()
            start(Number(duration), name.trim() || 'Timer finished')
          }}
        >
          <input
            maxLength={250}
            value={name}
            aria-label="Reminder"
            placeholder="What should I remind you about?"
            onChange={(e) => label(e.target.value)}
          />
          <label>
            <input
              aria-label="Minutes"
              type="number"
              required
              min="1"
              max="525600"
              value={duration}
              onChange={(e) => minutes(e.target.value)}
            />
            min
          </label>
          <button className="primary" disabled={disabled}>
            <Clock3 size={15} />
            Start
          </button>
        </form>
        <h3>Queue</h3>
        {!next && (
          <p className="muted">
            Start a preset or ask “Remind me in ten minutes to stretch.”
          </p>
        )}
        {items.map((n) => (
          <div className="task" key={n.id}>
            <div>
              <time>
                {new Date(stamp(n)).toLocaleString(undefined, {
                  month: 'short',
                  day: 'numeric',
                  hour: 'numeric',
                  minute: '2-digit',
                  hour12: true,
                })}
              </time>
              <p>{n.text}</p>
            </div>
            {stamp(n) <= now ? (
              <button
                className="primary"
                disabled={disabled}
                onClick={() => perform(() => api.request('ack', { id: n.id }))}
              >
                <Check size={14} />
                Done
              </button>
            ) : removing === n.id ? (
              <>
                <button
                  disabled={disabled}
                  onClick={() =>
                    perform(() => api.request('forget', { id: n.id }))
                  }
                >
                  Delete reminder
                </button>
                <button onClick={() => confirm(undefined)}>Keep</button>
              </>
            ) : (
              <>
                <time>{countdown(stamp(n) - now)}</time>
                <button title="Cancel reminder" onClick={() => confirm(n.id)}>
                  <X size={16} />
                </button>
              </>
            )}
          </div>
        ))}
        <p className="muted">
          Saved locally. Keep Jarvis open for alerts. Missed reminders appear
          when you return.
        </p>
      </div>
    </Panel>
  )
}

const samples = [
  ['Daily briefing', 'Briefing'],
  ['Set a timer', 'Set a 5 minute timer'],
  ['Quick math', 'What is 18% of 450?'],
  ['Convert units', 'Convert 72 F to C'],
  ['Find notes', 'Find notes about '],
  ['YouTube search', 'Search YouTube for '],
  ['Save a note', 'Remember that '],
  ['Plan my day', '/planner'],
  ['Local time', 'What is the time?'],
  ['Calendar', 'Open Google Calendar'],
  ['GitHub search', 'Search GitHub for '],
  ['Open YouTube', 'Open YouTube'],
  ['Weather', 'Weather in '],
  ['Processor and memory', 'Check my CPU and RAM usage'],
  ['Reminder', 'Remind me in 5 minutes to '],
  ['Google search', 'Search Google for '],
  ['Launch app', 'Open VS Code'],
  ['Today', 'What day is it?'],
  ['Activity', '/activity'],
  ['Memory', '/memory'],
  ['Music', 'Pause music'],
  ['Next track', 'Next song'],
  ['Voice input', '/listen'],
  ['Hand tracking', '/camera'],
]
export function Finder({ choose }: { choose: (cmd: string) => void }) {
  const [q, set] = useState('')
  const [i, pick] = useState(0)
  const input = useRef<HTMLInputElement>(null)
  useEffect(() => {
    const id = requestAnimationFrame(() => input.current?.focus())
    return () => cancelAnimationFrame(id)
  }, [])
  const hits = samples
    .filter((row) =>
      row.join(' ').toLowerCase().includes(q.trim().toLowerCase()),
    )
    .slice(0, q ? 8 : 4)
  return (
    <>
      <label className="finder">
        <Search size={17} />
        <input
          ref={input}
          aria-label="Find a command"
          placeholder="Search skills or type a command…"
          value={q}
          onChange={(e) => {
            pick(0)
            set(e.target.value)
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault()
              choose(hits[i]?.[1] || q)
            }
            if (hits.length && ['ArrowUp', 'ArrowDown'].includes(e.key)) {
              e.preventDefault()
              pick(
                (i + hits.length + (e.key === 'ArrowUp' ? -1 : 1)) %
                  hits.length,
              )
            }
          }}
        />
      </label>
      <div className="results">
        {hits.map(([title, cmd], n) => (
          <button
            key={title}
            className={i === n ? 'active' : ''}
            onClick={() => choose(cmd)}
          >
            <span>{title}</span>
            <small>{cmd}</small>
            <ArrowUpRight size={14} />
          </button>
        ))}
        {!hits.length && (
          <button onClick={() => choose(q)}>
            Use “{q}”<ChevronRight size={14} />
          </button>
        )}
      </div>
      <small className="muted">
        ↑ ↓ to browse · Enter to edit before sending
      </small>
    </>
  )
}
export function Speed({ reply: r }: { reply: Reply }) {
  if (!r.route || r.elapsed_ms === undefined) return null
  return (
    <small
      className="speed"
      title="Engine time through completion, excluding speech and transport"
    >
      {r.route} ·{' '}
      {r.elapsed_ms >= 1000
        ? (r.elapsed_ms / 1000).toFixed(2) + ' s'
        : r.elapsed_ms + ' ms'}
    </small>
  )
}
export function Copy({ text }: { text: string }) {
  const [status, set] = useState('Copy answer')
  return (
    <button
      className="text-button"
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(text)
          set('Copied')
        } catch {
          set('Select the text and press Ctrl+C')
        }
      }}
    >
      <Clipboard size={14} />
      {status}
    </button>
  )
}
