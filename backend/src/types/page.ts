// The page is just JSON: a theme plus an ordered list of blocks.
// The agent edits it through ops, the editor renders it, the publisher turns it into HTML.
export type BlockType =
  | 'hero'
  | 'about'
  | 'experience'
  | 'projects'
  | 'skills'
  | 'education'
  | 'contact';

export type ThemeName = 'paper' | 'midnight' | 'studio';

export interface Block {
  id: string;
  type: BlockType;
  data: Record<string, any>;
}

export interface Page {
  theme: ThemeName;
  blocks: Block[];
}

export type PageOp =
  | { op: 'set_theme'; theme: ThemeName }
  | { op: 'add_block'; block: Block; index?: number }
  | { op: 'update_block'; id: string; patch: Record<string, any> }
  | { op: 'set_field'; id: string; path: (string | number)[]; value: unknown }
  | { op: 'move_block'; id: string; toIndex: number }
  | { op: 'remove_block'; id: string };

// Events streamed to the browser while the agent works.
export type AgentEvent =
  | { type: 'narration'; text: string }
  | { type: 'op'; op: PageOp }
  | { type: 'done'; page: Page }
  | { type: 'error'; message: string };
