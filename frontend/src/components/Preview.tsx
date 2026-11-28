import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { usePortfolioStore } from '../store/usePortfolioStore';

export function Preview() {
  const page = usePortfolioStore((s) => s.page);
  const [src, setSrc] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (page.blocks.length === 0) return;
    let cancelled = false;
    const t = setTimeout(() => {
      api
        .preview(page)
        .then((r) => {
          if (cancelled) return;
          const url = URL.createObjectURL(new Blob([r.html], { type: 'text/html' }));
          setSrc((old) => {
            if (old) URL.revokeObjectURL(old);
            return url;
          });
          setError('');
        })
        .catch((e) => !cancelled && setError(e instanceof Error ? e.message : 'Preview failed.'));
    }, 350);
    return () => {
      cancelled = true;
      clearTimeout(t);
    };
  }, [page]);

  if (page.blocks.length === 0) return <p className="canvas-empty">Your sections will appear here as they are built.</p>;
  return (
    <>
      {error && <p className="panel-note error" style={{ padding: '8px 16px' }}>{error}</p>}
      <iframe
        className="preview-frame"
        title="Live preview of the published page"
        src={src}
        sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"
      />
    </>
  );
}
