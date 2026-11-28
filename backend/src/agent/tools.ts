import type OpenAI from 'openai';
import { BLOCK_TYPES, THEMES, normalizeBlockData } from '../services/blockSchema.js';
import type { Block, BlockType, Page, PageOp, ThemeName } from '../types/page.js';

const blockTypeEnum = { type: 'string', enum: BLOCK_TYPES } as const;

type ToolDef = { name: string; description: string; input_schema: Record<string, unknown> };

const defs: ToolDef[] = [
  {
    name: 'set_theme',
    description: 'Pick the visual theme for the portfolio.',
    input_schema: {
      type: 'object',
      properties: { theme: { type: 'string', enum: [...THEMES] } },
      required: ['theme'],
    },
  },
  {
    name: 'add_block',
    description:
      'Add a section to the page. Data shapes: hero {name, headline, location}; about {text}; experience {items:[{role, company, period, summary}]}; projects {items:[{title, description, url, tags[]}]}; skills {items:[string]}; education {items:[{school, degree, period}]}; contact {email, links:[{label, url}]}.',
    input_schema: {
      type: 'object',
      properties: {
        type: blockTypeEnum,
        data: { type: 'object', description: 'Content for this block, matching its shape.' },
        index: { type: 'integer', description: 'Optional position. Defaults to the end.' },
      },
      required: ['type', 'data'],
    },
  },
  {
    name: 'update_block',
    description: 'Change fields on an existing block. Provide only the fields to change (arrays are replaced whole).',
    input_schema: {
      type: 'object',
      properties: { id: { type: 'string' }, patch: { type: 'object' } },
      required: ['id', 'patch'],
    },
  },
  {
    name: 'move_block',
    description: 'Move a block to a new zero-based position.',
    input_schema: {
      type: 'object',
      properties: { id: { type: 'string' }, toIndex: { type: 'integer' } },
      required: ['id', 'toIndex'],
    },
  },
  {
    name: 'remove_block',
    description: 'Remove a block from the page.',
    input_schema: { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] },
  },
];

// OpenAI-style function tools, which is what Groq expects.
export const tools: OpenAI.Chat.Completions.ChatCompletionTool[] = defs.map((d) => ({
  type: 'function',
  function: { name: d.name, description: d.description, parameters: d.input_schema },
}));

export interface ToolOutcome {
  op: PageOp | null;
  result: string;
  isError?: boolean;
}

const newId = () => crypto.randomUUID().slice(0, 8);

/** Validates a tool call from the model and converts it to a page op. Errors are returned to the model so it can retry. */
export function toolCallToOp(name: string, input: any, page: Page): ToolOutcome {
  try {
    switch (name) {
      case 'set_theme': {
        if (!THEMES.includes(input?.theme)) throw new Error(`theme must be one of ${THEMES.join(', ')}`);
        return { op: { op: 'set_theme', theme: input.theme as ThemeName }, result: 'Theme set.' };
      }
      case 'add_block': {
        if (!BLOCK_TYPES.includes(input?.type)) throw new Error(`type must be one of ${BLOCK_TYPES.join(', ')}`);
        const block: Block = {
          id: newId(),
          type: input.type as BlockType,
          data: normalizeBlockData(input.type, input.data),
        };
        const index = Number.isInteger(input.index) ? input.index : undefined;
        return { op: { op: 'add_block', block, index }, result: `Added ${block.type} block with id ${block.id}.` };
      }
      case 'update_block': {
        const target = page.blocks.find((b) => b.id === input?.id);
        if (!target) throw new Error(`No block with id ${input?.id}`);
        const merged = normalizeBlockData(target.type, { ...target.data, ...(input.patch ?? {}) });
        return { op: { op: 'update_block', id: target.id, patch: merged }, result: 'Block updated.' };
      }
      case 'move_block': {
        if (!page.blocks.some((b) => b.id === input?.id)) throw new Error(`No block with id ${input?.id}`);
        if (!Number.isInteger(input.toIndex)) throw new Error('toIndex must be an integer');
        return { op: { op: 'move_block', id: input.id, toIndex: input.toIndex }, result: 'Block moved.' };
      }
      case 'remove_block': {
        if (!page.blocks.some((b) => b.id === input?.id)) throw new Error(`No block with id ${input?.id}`);
        return { op: { op: 'remove_block', id: input.id }, result: 'Block removed.' };
      }
      default:
        throw new Error(`Unknown tool ${name}`);
    }
  } catch (err) {
    return { op: null, result: `Error: ${(err as Error).message}`, isError: true };
  }
}
