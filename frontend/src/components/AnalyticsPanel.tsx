import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { usePortfolioStore } from '../store/usePortfolioStore';
import type { Analytics } from '../types/resume';

export function AnalyticsPanel() {
  const id = usePortfolioStore((s) => s.portfolioId)!;
  const publishedUrl = usePortfolioStore((s) => s.publishedUrl);
  const [data, setData] = useState<Analytics | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api.analytics(id).then(setData).catch((e: Error) => setError(e.message));
  }, [id, publishedUrl]);

  if (error) return <p className="panel-note error">{error}</p>;
  if (!data) return <p className="panel-note">Loading…</p>;
  if (!data.published) return <p className="panel-note">Publish your portfolio to start seeing visits and clicks here.</p>;

  const max = Math.max(1, ...data.daily.map((d) => d.count));
  return (
    <div className="analytics">
      <div className="stat">
        <span className="stat-num">{data.views}</span>
        <span className="stat-label">total views</span>
      </div>
      <h3>Last 14 days</h3>
      <div className="spark" role="img" aria-label={`Daily views over the last 14 days, peak ${max}`}>
        {data.daily.map((d) => (
          <span key={d.date} title={`${d.date}: ${d.count}`} style={{ height: `${Math.max(4, (d.count / max) * 100)}%` }} />
        ))}
      </div>
      <h3>Most clicked</h3>
      <Rows rows={data.clicks} empty="No clicks yet." />
      <h3>Where visitors come from</h3>
      <Rows rows={data.referrers} empty="No visits yet." />
      <p className="panel-note">No cookies and no IP addresses are stored.</p>
    </div>
  );
}

function Rows({ rows, empty }: { rows: { label: string; count: number }[]; empty: string }) {
  if (!rows.length) return <p className="panel-note">{empty}</p>;
  return (
    <ul className="rows">
      {rows.map((r) => (
        <li key={r.label}>
          <span>{r.label}</span>
          <strong>{r.count}</strong>
        </li>
      ))}
    </ul>
  );
}
