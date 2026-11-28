import { Router, type Response } from 'express';
import rateLimit from 'express-rate-limit';
import { z } from 'zod';
import { asyncHandler } from '../middleware/error.js';
import { runBuild, runEdit } from '../services/agentService.js';
import { pageSchema } from '../services/blockSchema.js';
import { resumeSchema } from '../types/resume.js';
import type { AgentEvent } from '../types/page.js';

export const agentRouter = Router();
agentRouter.use(rateLimit({ windowMs: 60_000, limit: 20, standardHeaders: true, legacyHeaders: false }));

// Server-Sent Events over POST (the browser reads the stream with fetch).
function openStream(res: Response) {
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache, no-transform',
    Connection: 'keep-alive',
    'X-Accel-Buffering': 'no',
  });
  let aborted = false;
  res.on('close', () => (aborted = true));
  return {
    emit: (e: AgentEvent) => !aborted && res.write(`data: ${JSON.stringify(e)}\n\n`),
    isAborted: () => aborted,
    end: () => res.end(),
  };
}

const buildBody = z.object({
  resume: resumeSchema,
  githubProjects: resumeSchema.shape.projects.optional(),
});

agentRouter.post(
  '/build',
  asyncHandler(async (req, res) => {
    const body = buildBody.parse(req.body);
    const stream = openStream(res);
    await runBuild(body.resume, body.githubProjects ?? [], stream);
    stream.end();
  }),
);

const editBody = z.object({ page: pageSchema, instruction: z.string().min(1).max(1000) });

agentRouter.post(
  '/edit',
  asyncHandler(async (req, res) => {
    const body = editBody.parse(req.body);
    const stream = openStream(res);
    await runEdit(body.page, body.instruction, stream);
    stream.end();
  }),
);
