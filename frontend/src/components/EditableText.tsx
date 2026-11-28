import { createElement, useLayoutEffect, useRef, type ClipboardEvent, type FocusEvent, type KeyboardEvent } from 'react';

interface Props {
  value: string;
  onCommit: (value: string) => void;
  tag?: 'h1' | 'h2' | 'h3' | 'p' | 'span' | 'div';
  className?: string;
  placeholder?: string;
  multiline?: boolean;
}

/** Plain-text inline editor. The DOM owns the text while focused; the store is updated on blur. */
export function EditableText({ value, onCommit, tag = 'span', className = '', placeholder, multiline = false }: Props) {
  const ref = useRef<HTMLElement>(null);

  useLayoutEffect(() => {
    const el = ref.current;
    if (el && document.activeElement !== el && el.textContent !== value) el.textContent = value;
  }, [value]);

  const onBlur = (e: FocusEvent<HTMLElement>) => {
    let next = e.currentTarget.innerText.replace(/\u00a0/g, ' ');
    next = multiline ? next.replace(/\n{3,}/g, '\n\n').trim() : next.replace(/\s*\n+\s*/g, ' ').trim();
    if (next !== value) onCommit(next);
  };
  const onKeyDown = (e: KeyboardEvent<HTMLElement>) => {
    if (e.key === 'Enter' && !multiline) {
      e.preventDefault();
      e.currentTarget.blur();
    }
    if (e.key === 'Escape') {
      e.currentTarget.textContent = value;
      e.currentTarget.blur();
    }
  };
  const onPaste = (e: ClipboardEvent<HTMLElement>) => {
    e.preventDefault();
    document.execCommand('insertText', false, e.clipboardData.getData('text/plain'));
  };

  return createElement(tag, {
    ref,
    className: `editable ${className}`.trim(),
    contentEditable: true,
    suppressContentEditableWarning: true,
    role: 'textbox',
    'aria-label': placeholder,
    'aria-multiline': multiline,
    'data-placeholder': placeholder,
    onBlur,
    onKeyDown,
    onPaste,
  });
}
