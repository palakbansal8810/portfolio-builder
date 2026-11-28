import type { CSSProperties } from 'react';
import type { PageStyle } from '../types/page';

export function styleVars(style?: PageStyle | null): CSSProperties {
  if (!style) return {};
  const v: Record<string, string> = {};
  const { background: bg, text: ink, accent } = style;
  if (bg) v['--bg'] = bg;
  if (ink) v['--ink'] = ink;
  if (accent) {
    v['--accent'] = accent;
    v['--accent2'] = accent;
    v['--on-accent'] = style.accentInk ?? '#fff';
    v['--glow'] = `color-mix(in srgb, ${accent} 22%, transparent)`;
  }
  if (bg && ink) {
    v['--muted'] = `color-mix(in srgb, ${ink} 68%, ${bg})`;
    v['--line'] = `color-mix(in srgb, ${ink} 20%, ${bg})`;
    v['--card'] = `color-mix(in srgb, ${ink} 7%, ${bg})`;
  }
  if (style.backgroundImage) {
    v['--bg-img'] = `url("${style.backgroundImage}")`;
  }
  const fontMap = {
    serif: "'Newsreader', Georgia, serif",
    sans: "'Bricolage Grotesque', system-ui, sans-serif",
    mono: "ui-monospace, 'Cascadia Code', 'Source Code Pro', monospace",
  };
  if (style.font && fontMap[style.font]) {
    v['--font'] = fontMap[style.font];
    v['--head'] = fontMap[style.font];
  }
  if (style.layout === 'compact') v['--page-max'] = '780px';
  else if (style.layout === 'wide') v['--page-max'] = '1200px';
  return v as CSSProperties;
}
