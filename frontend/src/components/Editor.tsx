import { useState } from 'react';
import { usePortfolioStore } from '../store/usePortfolioStore';
import { AgentCursor } from './AgentCursor';
import { AnalyticsPanel } from './AnalyticsPanel';
import { BuildLog } from './BuildLog';
import { Canvas } from './Canvas';
import { ChatBar } from './ChatBar';
import { Preview } from './Preview';
import { Toolbar } from './Toolbar';

export function Editor() {
  const [panel, setPanel] = useState<'assistant' | 'analytics'>('assistant');
  const [view, setView] = useState<'edit' | 'preview'>('edit');
  const sources = usePortfolioStore((s) => s.sources);
  return (
    <div className="editor">
      <Toolbar panel={panel} onPanel={setPanel} view={view} onView={setView} />
      <aside className="sidebar">
        {panel === 'assistant' ? (
          <>
            {sources && (sources.github || sources.linkedin) && (
              <div className="source-badges">
                {sources.github && (
                  <span className="source-pill" title={sources.github.html_url}>
                    GitHub: @{sources.github.username} ({sources.githubProjects?.length ?? 0} repos)
                  </span>
                )}
                {sources.linkedin && (
                  <span className="source-pill" title={sources.linkedin.url}>
                    LinkedIn: {sources.linkedin.name || sources.linkedin.handle}
                  </span>
                )}
              </div>
            )}
            <BuildLog />
            <ChatBar />
          </>
        ) : (
          <div className="log">
            <div className="log-head"><h2>Analytics</h2></div>
            <AnalyticsPanel />
          </div>
        )}
      </aside>
      <main className={`stage${view === 'preview' ? ' preview' : ''}`}>
        {view === 'edit' && <AgentCursor />}
        {view === 'preview' ? <Preview /> : <Canvas />}
      </main>
    </div>
  );
}
