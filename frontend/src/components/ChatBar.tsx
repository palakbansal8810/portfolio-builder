import { useState, type KeyboardEvent } from 'react';
import { usePortfolioStore } from '../store/usePortfolioStore';

const SUGGESTIONS = ['Make it more minimal', 'Move projects above experience', 'Shorten my about section'];

export function ChatBar() {
  const [text, setText] = useState('');
  const busy = usePortfolioStore((s) => s.busy);
  const ask = usePortfolioStore((s) => s.askAgent);

  const send = (value: string) => {
    const v = value.trim();
    if (!v || busy) return;
    ask(v);
    setText('');
  };
  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      send(text);
    }
  };

  return (
    <div className="chat">
      <div className="chips-row">
        {SUGGESTIONS.map((s) => (
          <button key={s} type="button" className="chip" disabled={busy} onClick={() => send(s)}>
            {s}
          </button>
        ))}
      </div>
      <label className="sr-only" htmlFor="chat-input">
        Ask the assistant to change your page
      </label>
      <textarea
        id="chat-input"
        rows={2}
        value={text}
        disabled={busy}
        placeholder="Ask for a change…"
        onChange={(e) => setText(e.target.value)}
        onKeyDown={onKeyDown}
      />
      <button type="button" className="btn btn-primary" disabled={busy || !text.trim()} onClick={() => send(text)}>
        Send
      </button>
    </div>
  );
}
