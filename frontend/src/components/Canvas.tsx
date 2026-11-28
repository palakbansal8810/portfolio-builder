import { closestCenter, DndContext, KeyboardSensor, PointerSensor, useSensor, useSensors, type DragEndEvent } from '@dnd-kit/core';
import { SortableContext, sortableKeyboardCoordinates, verticalListSortingStrategy } from '@dnd-kit/sortable';
import { styleVars } from '../lib/styleVars';
import { usePortfolioStore } from '../store/usePortfolioStore';
import { BlockCard } from './BlockCard';

export function Canvas() {
  const page = usePortfolioStore((s) => s.page);
  const edit = usePortfolioStore((s) => s.edit);
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );

  const onDragEnd = ({ active, over }: DragEndEvent) => {
    if (!over || active.id === over.id) return;
    const toIndex = page.blocks.findIndex((b) => b.id === over.id);
    if (toIndex >= 0) edit({ op: 'move_block', id: String(active.id), toIndex });
  };

  const pinnedBlock = page.blocks.find((b) => b.type === 'image' && b.data?.pinned);
  const pinnedAlign = pinnedBlock?.data?.align === 'left' ? 'left' : 'right';
  const flowBlocks = pinnedBlock ? page.blocks.filter((b) => b.id !== pinnedBlock.id) : page.blocks;

  return (
    <div className="canvas-wrap">
      <div
        className={`pf theme-${page.theme}${page.style?.flat ? ' flat' : ''}${page.style?.pattern === 'flowers' ? ' pat-flowers' : ''}${page.style?.backgroundImage ? ' has-bg-img' : ''}${pinnedBlock ? ` has-pinned-${pinnedAlign}` : ''}`}
        style={styleVars(page.style)}
      >
        {pinnedBlock && typeof pinnedBlock.data?.url === 'string' && /^(https?:\/\/|data:image\/)/i.test(pinnedBlock.data.url) && (
          <aside className={`pf-pinned-photo align-${pinnedAlign} block`} data-block-id={pinnedBlock.id} aria-label="Pinned photo">
            <div className="block-bar">
              <span className="bar-label">Pinned photo</span>
              <button
                type="button"
                className="bar-btn"
                onClick={() => edit({ op: 'remove_block', id: pinnedBlock.id })}
                aria-label="Delete the pinned photo"
              >
                Delete
              </button>
            </div>
            <figure className="pf-img-frame">
              <img src={pinnedBlock.data.url} alt={pinnedBlock.data.alt || 'Pinned portrait'} />
              {pinnedBlock.data.caption && <figcaption>{pinnedBlock.data.caption}</figcaption>}
            </figure>
          </aside>
        )}
        {page.blocks.length === 0 ? (
          <p className="canvas-empty">Your sections will appear here as they are built.</p>
        ) : (
          <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={onDragEnd}>
            <SortableContext items={flowBlocks.map((b) => b.id)} strategy={verticalListSortingStrategy}>
              {flowBlocks.map((b) => (
                <BlockCard key={b.id} block={b} />
              ))}
            </SortableContext>
          </DndContext>
        )}
      </div>
    </div>
  );
}
