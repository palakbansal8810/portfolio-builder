import { useEffect, useRef, useState } from 'react';
import { usePortfolioStore } from '../store/usePortfolioStore';

/**
 * Renders a "computer-use" style virtual AI cursor and live action HUD
 * over the stage while the agent is building or editing the portfolio.
 */
export function AgentCursor() {
  const busy = usePortfolioStore((s) => s.busy);
  const touchedId = usePortfolioStore((s) => s.touchedId);
  const activeAction = usePortfolioStore((s) => s.activeAction);
  const page = usePortfolioStore((s) => s.page);

  const [pos, setPos] = useState<{ x: number; y: number } | null>(null);
  const [clicking, setClicking] = useState(false);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    if (!busy) {
      setPos(null);
      setClicking(false);
      return;
    }

    const stage = document.querySelector('.stage') as HTMLElement | null;
    if (!stage) return;

    const target =
      (touchedId ? (stage.querySelector(`[data-block-id="${touchedId}"]`) as HTMLElement | null) : null) ??
      (stage.querySelector('.pf') as HTMLElement | null);

    if (!target) return;

    const stageRect = stage.getBoundingClientRect();
    const targetRect = target.getBoundingClientRect();

    // Point near the upper-center / interactive header of the target block
    const x = Math.max(24, Math.min(stageRect.width - 140, targetRect.left - stageRect.left + Math.min(targetRect.width * 0.45, 220)));
    const y = Math.max(56, Math.min(stageRect.height - 64, targetRect.top - stageRect.top + Math.min(targetRect.height * 0.3, 60)));

    setPos({ x, y });
    setClicking(true);
    if (timerRef.current) clearTimeout(timerRef.current);
    timerRef.current = setTimeout(() => setClicking(false), 380);
  }, [busy, touchedId, activeAction, page]);

  if (!busy) return null;

  return (
    <>
      <div className="agent-hud" role="status" aria-live="polite">
        <span className="agent-dot" aria-hidden="true" />
        <span className="agent-hud-label">AI Agent · Computer Use</span>
        <span className="agent-hud-action">{activeAction || 'Working on layout…'}</span>
      </div>

      {pos && (
        <div
          className={`agent-cursor${clicking ? ' clicking' : ''}`}
          style={{ transform: `translate3d(${pos.x}px, ${pos.y}px, 0)` }}
          aria-hidden="true"
        >
          <svg className="agent-pointer" width="22" height="22" viewBox="0 0 24 24" fill="none">
            <path
              d="M4 3L20 11.5L12.5 13.8L9.5 21L4 3Z"
              fill="#0f766e"
              stroke="#ffffff"
              strokeWidth="2"
              strokeLinejoin="round"
            />
          </svg>
          {clicking && <span className="agent-cursor-ripple" />}
          <span className="agent-cursor-tag">{activeAction || 'Editing…'}</span>
        </div>
      )}
    </>
  );
}
