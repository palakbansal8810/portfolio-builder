import { usePortfolioStore } from '../store/usePortfolioStore';
import type { Block } from '../types/page';
import { EditableText } from './EditableText';

const splitList = (v: string) => v.split(',').map((s) => s.trim()).filter(Boolean);

function Remove({ onClick, label }: { onClick: () => void; label: string }) {
  return (
    <button type="button" className="pf-remove" onClick={onClick} aria-label={label}>
      Remove
    </button>
  );
}

function Add({ onClick, children }: { onClick: () => void; children: string }) {
  return (
    <button type="button" className="pf-add" onClick={onClick}>
      {children}
    </button>
  );
}

/** Renders one block with every text field editable in place. */
export function BlockContent({ block }: { block: Block }) {
  const edit = usePortfolioStore((s) => s.edit);
  const d = block.data;
  const set = (path: (string | number)[], value: unknown) => edit({ op: 'set_field', id: block.id, path, value });
  const items: any[] = d.items ?? [];
  const removeAt = (i: number) => set(['items'], items.filter((_, n) => n !== i));
  const append = (item: unknown) => set(['items'], [...items, item]);

  switch (block.type) {
    case 'hero':
      return (
        <header className="pf-hero">
          <EditableText tag="h1" value={d.name} placeholder="Your name" onCommit={(v) => set(['name'], v)} />
          <EditableText tag="p" className="pf-headline" value={d.headline} placeholder="What you do, in a line" onCommit={(v) => set(['headline'], v)} />
          <EditableText tag="p" className="pf-meta" value={d.location} placeholder="Location" onCommit={(v) => set(['location'], v)} />
        </header>
      );

    case 'about':
      return (
        <section className="pf-section">
          <h2>About</h2>
          <EditableText tag="p" multiline value={d.text} placeholder="Write a few sentences about yourself" onCommit={(v) => set(['text'], v)} />
        </section>
      );

    case 'experience':
      return (
        <section className="pf-section">
          <h2>Experience</h2>
          {items.map((it, i) => (
            <div className="pf-item" key={i}>
              <h3>
                <EditableText value={it.role} placeholder="Role" onCommit={(v) => set(['items', i, 'role'], v)} />
                <span className="pf-at"> at </span>
                <EditableText value={it.company} placeholder="Company" onCommit={(v) => set(['items', i, 'company'], v)} />
              </h3>
              <EditableText tag="div" className="pf-when" value={it.period} placeholder="Dates" onCommit={(v) => set(['items', i, 'period'], v)} />
              <EditableText tag="p" multiline value={it.summary} placeholder="What you did and achieved" onCommit={(v) => set(['items', i, 'summary'], v)} />
              <Remove onClick={() => removeAt(i)} label={`Remove ${it.role || 'this role'}`} />
            </div>
          ))}
          <Add onClick={() => append({ role: '', company: '', period: '', summary: '' })}>Add a role</Add>
        </section>
      );

    case 'projects':
      return (
        <section className="pf-section">
          <h2>Projects</h2>
          {items.map((it, i) => (
            <div className="pf-item" key={i}>
              <EditableText tag="h3" value={it.title} placeholder="Project name" onCommit={(v) => set(['items', i, 'title'], v)} />
              <EditableText tag="p" multiline value={it.description} placeholder="What it is and why it matters" onCommit={(v) => set(['items', i, 'description'], v)} />
              <EditableText tag="div" className="pf-when" value={it.url} placeholder="Link (https://...)" onCommit={(v) => set(['items', i, 'url'], v)} />
              <EditableText tag="div" className="pf-when" value={(it.tags ?? []).join(', ')} placeholder="Tags, separated by commas" onCommit={(v) => set(['items', i, 'tags'], splitList(v))} />
              <Remove onClick={() => removeAt(i)} label={`Remove ${it.title || 'this project'}`} />
            </div>
          ))}
          <Add onClick={() => append({ title: '', description: '', url: '', tags: [] })}>Add a project</Add>
        </section>
      );

    case 'skills':
      return (
        <section className="pf-section">
          <h2>Skills</h2>
          <EditableText tag="p" value={items.join(', ')} placeholder="Skills, separated by commas" onCommit={(v) => set(['items'], splitList(v))} />
        </section>
      );

    case 'education':
      return (
        <section className="pf-section">
          <h2>Education</h2>
          {items.map((it, i) => (
            <div className="pf-item" key={i}>
              <EditableText tag="h3" value={it.school} placeholder="School" onCommit={(v) => set(['items', i, 'school'], v)} />
              <EditableText tag="div" className="pf-when" value={it.degree} placeholder="Degree" onCommit={(v) => set(['items', i, 'degree'], v)} />
              <EditableText tag="div" className="pf-when" value={it.period} placeholder="Dates" onCommit={(v) => set(['items', i, 'period'], v)} />
              <Remove onClick={() => removeAt(i)} label={`Remove ${it.school || 'this entry'}`} />
            </div>
          ))}
          <Add onClick={() => append({ school: '', degree: '', period: '' })}>Add education</Add>
        </section>
      );

    case 'contact': {
      const links: { label: string; url: string }[] = d.links ?? [];
      return (
        <section className="pf-section">
          <h2>Contact</h2>
          <EditableText tag="p" value={d.email} placeholder="Email address" onCommit={(v) => set(['email'], v)} />
          {links.map((l, i) => (
            <div className="pf-link-row" key={i}>
              <EditableText value={l.label} placeholder="Label" onCommit={(v) => set(['links', i, 'label'], v)} />
              <EditableText className="pf-when" value={l.url} placeholder="https://..." onCommit={(v) => set(['links', i, 'url'], v)} />
              <Remove onClick={() => set(['links'], links.filter((_, n) => n !== i))} label={`Remove ${l.label || 'this link'}`} />
            </div>
          ))}
          <Add onClick={() => set(['links'], [...links, { label: '', url: '' }])}>Add a link</Add>
        </section>
      );
    }

    case 'image': {
      const align = d.align === 'left' || d.align === 'center' ? d.align : 'right';
      const validUrl = typeof d.url === 'string' && /^(https?:\/\/|data:image\/)/i.test(d.url);
      const hasCopy = Boolean(d.title || d.text);
      const fig = (
        <figure className="pf-img-frame">
          {validUrl ? (
            <img src={d.url} alt={d.alt || 'Portfolio image'} />
          ) : (
            <div className="pf-img-empty">Add an image URL</div>
          )}
          <figcaption>
            <EditableText tag="div" value={d.caption} placeholder="Optional caption" onCommit={(v) => set(['caption'], v)} />
          </figcaption>
        </figure>
      );
      return (
        <section className={`pf-section pf-image align-${align}${hasCopy ? ' pf-split' : ''}`}>
          {d.pinned && <span className="pf-pin-badge">Pinned on scroll ({align})</span>}
          {hasCopy ? (
            <div className="pf-split-grid">
              {align === 'left' && fig}
              <div className="pf-split-copy">
                {(d.title !== undefined) && (
                  <EditableText tag="h2" value={d.title} placeholder="Heading" onCommit={(v) => set(['title'], v)} />
                )}
                <EditableText tag="p" multiline value={d.text} placeholder="Write content to appear beside the image" onCommit={(v) => set(['text'], v)} />
              </div>
              {align !== 'left' && fig}
            </div>
          ) : (
            fig
          )}
        </section>
      );
    }

    case 'custom':
      return (
        <section className={`pf-section pf-custom align-${d.align || 'left'}`}>
          <EditableText tag="h2" value={d.title} placeholder="Section title" onCommit={(v) => set(['title'], v)} />
          <EditableText tag="p" multiline value={d.text} placeholder="Write your custom section text" onCommit={(v) => set(['text'], v)} />
        </section>
      );
  }
}
