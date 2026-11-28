import type { Page, PageOp } from '../types/page';

export const emptyPage = (): Page => ({ theme: 'paper', style: null, blocks: [] });

function setIn(obj: any, path: (string | number)[], value: unknown): any {
  if (path.length === 0) return value;
  const [head, ...rest] = path;
  const copy = Array.isArray(obj) ? [...obj] : { ...(obj ?? {}) };
  copy[head as any] = setIn(copy[head as any], rest, value);
  return copy;
}

// Pure reducer. The frontend ships an identical copy so both sides always agree.
export function applyOp(page: Page, op: PageOp): Page {
  switch (op.op) {
    case 'set_theme':
      return { ...page, theme: op.theme, style: null };
    case 'set_style':
      return { ...page, style: op.style };
    case 'add_block': {
      const blocks = [...page.blocks];
      const at = Math.min(Math.max(op.index ?? blocks.length, 0), blocks.length);
      blocks.splice(at, 0, op.block);
      return { ...page, blocks };
    }
    case 'update_block':
      return {
        ...page,
        blocks: page.blocks.map((b) => (b.id === op.id ? { ...b, data: { ...b.data, ...op.patch } } : b)),
      };
    case 'set_field':
      return {
        ...page,
        blocks: page.blocks.map((b) => (b.id === op.id ? { ...b, data: setIn(b.data, op.path, op.value) } : b)),
      };
    case 'move_block': {
      const from = page.blocks.findIndex((b) => b.id === op.id);
      if (from < 0) return page;
      const blocks = [...page.blocks];
      const [moved] = blocks.splice(from, 1);
      blocks.splice(Math.min(Math.max(op.toIndex, 0), blocks.length), 0, moved);
      return { ...page, blocks };
    }
    case 'remove_block':
      return { ...page, blocks: page.blocks.filter((b) => b.id !== op.id) };
  }
}
