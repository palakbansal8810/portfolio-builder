import type OpenAI from 'openai';
import { config, hasLlm } from '../config.js';
import { BUILD_SYSTEM, EDIT_SYSTEM, buildUserPrompt, editUserPrompt } from '../agent/prompts.js';
import { toolCallToOp, tools } from '../agent/tools.js';
import type { AgentEvent, Page } from '../types/page.js';
import type { ParsedResume, ResumeProject } from '../types/resume.js';
import { runFallbackBuild } from './fallbackBuilder.js';
import { llm } from './llm.js';
import { applyOp, emptyPage } from './pageOps.js';

type Emit = (e: AgentEvent) => void;
interface RunCtx {
  emit: Emit;
  isAborted: () => boolean;
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
// Some models call one tool per turn, and a full page is about 9 calls, so leave headroom.
const MAX_TURNS = 16;

async function agentLoop(system: string, userContent: string, start: Page, ctx: RunCtx): Promise<Page> {
  let page = start;
  const messages: OpenAI.Chat.Completions.ChatCompletionMessageParam[] = [
    { role: 'system', content: system },
    { role: 'user', content: userContent },
  ];

  for (let turn = 0; turn < MAX_TURNS && !ctx.isAborted(); turn++) {
    const res = await llm.chat.completions.create({
      model: config.llmModel,
      messages,
      tools,
      tool_choice: 'auto',
      temperature: 0.4,
      max_completion_tokens: 4096,
    });
    const msg = res.choices[0]?.message;
    if (!msg) break;

    if (msg.content?.trim()) ctx.emit({ type: 'narration', text: msg.content.trim() });
    const calls = (msg.tool_calls ?? []).filter((c) => c.type === 'function');
    if (calls.length === 0) break;

    // Keep only the fields the API expects when echoing the assistant turn back.
    messages.push({ role: 'assistant', content: msg.content ?? null, tool_calls: msg.tool_calls });

    for (const call of calls) {
      if (ctx.isAborted()) return page;
      let input: unknown = {};
      let parseError = '';
      try {
        input = call.function.arguments ? JSON.parse(call.function.arguments) : {};
      } catch {
        parseError = 'Error: tool arguments were not valid JSON. Send a single valid JSON object.';
      }

      const outcome = parseError
        ? { op: null, result: parseError }
        : toolCallToOp(call.function.name, input, page);

      if (outcome.op) {
        page = applyOp(page, outcome.op);
        ctx.emit({ type: 'op', op: outcome.op });
        await sleep(config.buildStepDelayMs); // pacing for the "watch it build" effect
      }
      messages.push({ role: 'tool', tool_call_id: call.id, content: outcome.result });
    }
  }
  return page;
}

export async function runBuild(
  resume: ParsedResume,
  extraProjects: ResumeProject[],
  ctx: RunCtx,
): Promise<void> {
  let page = emptyPage();
  try {
    if (hasLlm) {
      page = await agentLoop(BUILD_SYSTEM, buildUserPrompt(resume, extraProjects), page, ctx);
    } else {
      await runFallbackBuild(resume, extraProjects, {
        narrate: (text) => ctx.emit({ type: 'narration', text }),
        aborted: ctx.isAborted,
        op: async (op) => {
          page = applyOp(page, op);
          ctx.emit({ type: 'op', op });
          await sleep(config.buildStepDelayMs);
        },
      });
    }
    ctx.emit({ type: 'done', page });
  } catch (err) {
    ctx.emit({ type: 'error', message: friendlyError(err) });
  }
}

export async function runEdit(page: Page, instruction: string, ctx: RunCtx): Promise<void> {
  try {
    if (!hasLlm) {
      ctx.emit({ type: 'narration', text: 'Chat edits need a GROQ_API_KEY on the server. You can still drag blocks and edit text directly.' });
      ctx.emit({ type: 'done', page });
      return;
    }
    const next = await agentLoop(EDIT_SYSTEM, editUserPrompt(page, instruction), page, ctx);
    ctx.emit({ type: 'done', page: next });
  } catch (err) {
    ctx.emit({ type: 'error', message: friendlyError(err) });
  }
}

function friendlyError(err: unknown): string {
  const msg = err instanceof Error ? err.message : String(err);
  if (/401|invalid api key|authentication/i.test(msg)) return 'The AI service rejected the API key. Check GROQ_API_KEY on the server.';
  if (/429|rate limit/i.test(msg)) return 'Groq rate limit reached. Wait a moment and try again.';
  if (/model.*(not found|decommission|does not exist)|decommissioned/i.test(msg)) return 'That model is not available on Groq. Set GROQ_MODEL to a current tool-capable model.';
  return `Something went wrong while building: ${msg}`;
}
