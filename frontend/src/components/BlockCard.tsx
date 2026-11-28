import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { useEffect, useRef } from 'react';
import { usePortfolioStore } from '../store/usePortfolioStore';
import type { Block } from '../types/page';
import { BlockContent } from './BlockContent';

const LABEL: Record<Block['type'], string> = {
  hero: 'Header',
  about: 'About',
  experience: 'Experience',
  projects: 'Projects',
  skills: 'Skills',
  education: 'Education',
  contact: 'Contact',
  image: 'Image',
  custom: 'Custom',
};

export function BlockCard({ block }: { block: Block }) {
  const edit = usePortfolioStore((s) => s.edit);
  const flash = usePortfolioStore((s) => s.touchedId === block.id);
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id: block.id });
  const wrapRef = useRef<HTMLDivElement | null>(null);

  // Follow the agent: bring whatever it just touched into view.
  useEffect(() => {
    if (!flash) return;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    wrapRef.current?.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
  }, [flash]);

  return (
    <div
      data-block-id={block.id}
      ref={(node) => {
        setNodeRef(node);
        wrapRef.current = node;
      }}
      style={{ transform: CSS.Transform.toString(transform), transition }}
      className={`block${isDragging ? ' dragging' : ''}${flash ? ' flash' : ''}`}
    >
      <div className="block-bar">
        <button type="button" className="bar-btn handle" aria-label={`Reorder the ${LABEL[block.type]} section`} {...attributes} {...listeners}>
          Drag
        </button>
        <span className="bar-label">{LABEL[block.type]}</span>
        <button
          type="button"
          className="bar-btn"
          onClick={() => edit({ op: 'remove_block', id: block.id })}
          aria-label={`Delete the ${LABEL[block.type]} section`}
        >
          Delete
        </button>
      </div>
      <BlockContent block={block} />
    </div>
  );
}
