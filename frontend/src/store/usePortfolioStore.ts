import { create } from 'zustand';
import { API, api } from '../lib/api';
import { applyOp, emptyPage } from '../lib/pageOps';
import { streamPost } from '../lib/sse';
import type { AgentEvent, Block, Page, PageOp } from '../types/page';
import type { GitHubProfile, LinkedInProfile, ParsedResume, ResumeProject } from '../types/resume';

export interface LogEntry {
  id: number;
  kind: 'narration' | 'step' | 'error';
  text: string;
}

export interface ConnectedSources {
  github?: GitHubProfile | null;
  githubProjects?: ResumeProject[];
  linkedin?: LinkedInProfile | null;
}

type SaveState = 'idle' | 'saving' | 'saved' | 'error';

interface State {
  portfolioId: string | null;
  page: Page;
  past: Page[];
  future: Page[];
  log: LogEntry[];
  busy: boolean;
  touchedId: string | null;
  activeAction: string | null;
  sources: ConnectedSources | null;
  save: SaveState;
  publishedUrl: string | null;

  begin: (id: string, resume: ParsedResume, githubProjects: ResumeProject[], sources?: ConnectedSources | null, photoUrl?: string | null) => void;
  edit: (op: PageOp) => void;
  undo: () => void;
  redo: () => void;
  askAgent: (instruction: string) => void;
  stop: () => void;
  setSave: (s: SaveState) => void;
  setPublishedUrl: (url: string) => void;
  leave: () => void;
}

const BLOCK_LABEL: Record<Block['type'], string> = {
  hero: 'header',
  about: 'about',
  experience: 'experience',
  projects: 'projects',
  skills: 'skills',
  education: 'education',
  contact: 'contact',
  image: 'image',
  custom: 'custom',
};

let controller: AbortController | null = null;
let nextLogId = 1;
const HISTORY_LIMIT = 50;

function describe(op: PageOp, page: Page): string | null {
  switch (op.op) {
    case 'set_theme':
      return `Set the ${op.theme} theme`;
    case 'set_style':
      return 'Changed the colours';
    case 'add_block':
      return `Added the ${BLOCK_LABEL[op.block.type]} section`;
    case 'update_block':
    case 'set_field': {
      const b = page.blocks.find((x) => x.id === op.id);
      return b ? `Updated the ${BLOCK_LABEL[b.type]} section` : null;
    }
    case 'move_block': {
      const b = page.blocks.find((x) => x.id === op.id);
      return b ? `Moved the ${BLOCK_LABEL[b.type]} section` : null;
    }
    case 'remove_block': {
      const b = page.blocks.find((x) => x.id === op.id);
      return b ? `Removed the ${BLOCK_LABEL[b.type]} section` : null;
    }
  }
}

const touchedId = (op: PageOp): string | null =>
  op.op === 'add_block' ? op.block.id : 'id' in op ? op.id : null;

export const usePortfolioStore = create<State>((set, get) => {
  const log = (kind: LogEntry['kind'], text: string) =>
    set((s) => ({ log: [...s.log, { id: nextLogId++, kind, text }] }));

  async function run(path: string, body: unknown) {
    controller?.abort();
    const ctrl = new AbortController();
    controller = ctrl;
    // The whole agent run is one undo step.
    set((s) => ({ busy: true, activeAction: 'Inspecting page…', past: [...s.past, s.page].slice(-HISTORY_LIMIT), future: [] }));

    const onEvent = (e: AgentEvent) => {
      if (e.type === 'narration') {
        log('narration', e.text);
        if (/^(Fetching|Updating|Adding|Moving|Removing|Setting|Changing)/i.test(e.text)) {
          set({ activeAction: e.text.length > 52 ? `${e.text.slice(0, 49)}…` : e.text });
        }
      } else if (e.type === 'error') log('error', e.message);
      else if (e.type === 'op') {
        const label = describe(e.op, get().page);
        set((s) => ({
          page: applyOp(s.page, e.op),
          touchedId: touchedId(e.op),
          activeAction: label ?? 'Updating layout…',
        }));
        if (label) log('step', label);
      } else if (e.type === 'done') set({ page: e.page });
    };

    try {
      await streamPost(`${API}${path}`, body, onEvent, ctrl.signal);
    } catch (err) {
      if (!(err instanceof DOMException && err.name === 'AbortError')) {
        log('error', err instanceof Error ? err.message : 'The builder stopped unexpectedly.');
      }
    } finally {
      if (controller === ctrl) controller = null;
      set({ busy: false, touchedId: null, activeAction: null });
    }
  }

  return {
    portfolioId: null,
    page: emptyPage(),
    past: [],
    future: [],
    log: [],
    busy: false,
    touchedId: null,
    activeAction: null,
    sources: null,
    save: 'idle',
    publishedUrl: null,

    begin: (id, resume, githubProjects, sources = null, photoUrl = null) => {
      set({
        portfolioId: id,
        page: emptyPage(),
        past: [],
        future: [],
        log: [],
        sources,
        publishedUrl: null,
        save: 'idle',
      });
      void run('/agent/build', { resume, githubProjects, photoUrl: photoUrl || null });
    },

    // Direct user edits: typing, dragging, theme changes.
    edit: (op) =>
      set((s) => ({
        page: applyOp(s.page, op),
        past: [...s.past, s.page].slice(-HISTORY_LIMIT),
        future: [],
      })),

    undo: () =>
      set((s) => (s.past.length ? { page: s.past[s.past.length - 1], past: s.past.slice(0, -1), future: [s.page, ...s.future] } : s)),
    redo: () =>
      set((s) => (s.future.length ? { page: s.future[0], past: [...s.past, s.page], future: s.future.slice(1) } : s)),

    askAgent: (instruction) => {
      log('narration', `You: ${instruction}`);
      void run('/agent/edit', { page: get().page, instruction });
    },

    stop: () => controller?.abort(),
    setSave: (save) => set({ save }),
    setPublishedUrl: (publishedUrl) => set({ publishedUrl }),
    leave: () => {
      controller?.abort();
      set({ portfolioId: null, page: emptyPage(), past: [], future: [], log: [], publishedUrl: null });
    },
  };
});

// Autosave: runs outside React so it survives re-renders. Waits until the agent is idle.
let saveTimer: ReturnType<typeof setTimeout> | undefined;
usePortfolioStore.subscribe((s, prev) => {
  if (!s.portfolioId || s.page === prev.page || s.busy) return;
  clearTimeout(saveTimer);
  const { portfolioId, page } = s;
  usePortfolioStore.getState().setSave('saving');
  saveTimer = setTimeout(async () => {
    try {
      await api.savePage(portfolioId, page);
      usePortfolioStore.getState().setSave('saved');
    } catch {
      usePortfolioStore.getState().setSave('error');
    }
  }, 800);
});
