import { useEffect, useRef } from 'react';
import { usePortfolioStore } from '../store/usePortfolioStore';

export function BuildLog() {
  const log = usePortfolioStore((s) => s.log);
  const busy = usePortfolioStore((s) => s.busy);
  const stop = usePortfolioStore((s) => s.stop);
  const endRef = useRef<HTMLLIElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: 'end' });
  }, [log.length]);

  return (
    <div className="log">
      <div className="log-head">
        <h2>{busy ? 'Building your page' : 'Activity'}</h2>
        {busy && (
          <button type="button" className="btn btn-quiet" onClick={stop}>
            Stop
          </button>
        )}
      </div>
      <ol className="log-list" aria-live="polite">
        {log.length === 0 && <li className="log-empty">Changes the assistant makes will be listed here.</li>}
        {log.map((e) => (
          <li key={e.id} className={`log-${e.kind}`}>
            {e.text}
          </li>
        ))}
        <li ref={endRef} aria-hidden />
      </ol>
    </div>
  );
}
