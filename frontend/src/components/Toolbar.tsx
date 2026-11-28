import { useState } from 'react';
import { api } from '../lib/api';
import { usePortfolioStore } from '../store/usePortfolioStore';
import type { ThemeName } from '../types/page';

const THEMES: { id: ThemeName; label: string }[] = [
  { id: 'paper', label: 'Paper' },
  { id: 'midnight', label: 'Midnight' },
  { id: 'studio', label: 'Studio' },
];

const SAVE_TEXT = { idle: '', saving: 'Saving…', saved: 'All changes saved', error: 'Could not save' };

interface Props {
  panel: 'assistant' | 'analytics';
  onPanel: (p: 'assistant' | 'analytics') => void;
  view: 'edit' | 'preview';
  onView: (v: 'edit' | 'preview') => void;
}

export function Toolbar({ panel, onPanel, view, onView }: Props) {
  const { portfolioId, page, past, future, busy, save, publishedUrl } = usePortfolioStore();
  const { edit, undo, redo, setSave, setPublishedUrl, leave } = usePortfolioStore.getState();
  const [publishing, setPublishing] = useState(false);
  const [message, setMessage] = useState('');

  const publish = async () => {
    if (!portfolioId) return;
    setPublishing(true);
    setMessage('');
    try {
      await api.savePage(portfolioId, page);
      setSave('saved');
      const { url } = await api.publish(portfolioId);
      setPublishedUrl(url);
    } catch (e) {
      setMessage(e instanceof Error ? e.message : 'Publishing failed.');
    } finally {
      setPublishing(false);
    }
  };

  const copy = async () => {
    if (!publishedUrl) return;
    await navigator.clipboard.writeText(publishedUrl).catch(() => {});
    setMessage('Link copied');
    setTimeout(() => setMessage(''), 2000);
  };

  return (
    <header className="toolbar">
      <div className="toolbar-left">
        <button type="button" className="brand" onClick={leave} aria-label="Start over with a new resume">
          Portfolio Builder
        </button>
        <span className="save-state" role="status">{SAVE_TEXT[save]}</span>
      </div>

      <div className="segmented" role="group" aria-label="View">
        <button type="button" aria-pressed={view === 'edit'} onClick={() => onView('edit')}>Edit</button>
        <button type="button" aria-pressed={view === 'preview'} onClick={() => onView('preview')}>Preview</button>
      </div>

      <div className="segmented" role="group" aria-label="Theme">
        {THEMES.map((t) => (
          <button key={t.id} type="button" aria-pressed={page.theme === t.id && !page.style} disabled={busy} onClick={() => edit({ op: 'set_theme', theme: t.id })}>
            {t.label}
          </button>
        ))}
      </div>

      <div className="toolbar-right">
        <button type="button" className="btn btn-quiet" disabled={!past.length || busy} onClick={undo}>Undo</button>
        <button type="button" className="btn btn-quiet" disabled={!future.length || busy} onClick={redo}>Redo</button>
        <button type="button" className="btn btn-quiet" aria-pressed={panel === 'analytics'} onClick={() => onPanel(panel === 'analytics' ? 'assistant' : 'analytics')}>
          Analytics
        </button>
        {publishedUrl && (
          <>
            <a className="btn btn-quiet" href={publishedUrl} target="_blank" rel="noopener noreferrer">View live</a>
            <button type="button" className="btn btn-quiet" onClick={copy}>Copy link</button>
          </>
        )}
        <button type="button" className="btn btn-primary" disabled={busy || publishing || page.blocks.length === 0} onClick={publish}>
          {publishing ? 'Publishing…' : publishedUrl ? 'Republish' : 'Publish'}
        </button>
        <span className="toolbar-msg" role="status">{message}</span>
      </div>
    </header>
  );
}
