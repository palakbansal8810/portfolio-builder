import { promises as fs } from 'node:fs';
import cors from 'cors';
import express from 'express';
import { config, hasLlm } from './config.js';
import { errorHandler } from './middleware/error.js';
import { agentRouter } from './routes/agent.js';
import { analyticsRouter } from './routes/analytics.js';
import { githubRouter } from './routes/github.js';
import { portfoliosRouter } from './routes/portfolios.js';
import { resumeRouter } from './routes/resume.js';

await fs.mkdir(config.publishedDir, { recursive: true });

const app = express();
app.disable('x-powered-by');
app.use(express.json({ limit: '1mb' }));

// Published pages post analytics from their own origin, so this route is open to any origin.
app.use('/api/analytics', cors(), analyticsRouter);

app.use(cors({ origin: config.clientOrigin }));
app.get('/api/health', (_req, res) => res.json({ ok: true, aiEnabled: hasLlm }));
app.use('/api/resume', resumeRouter);
app.use('/api/github', githubRouter);
app.use('/api/agent', agentRouter);
app.use('/api/portfolios', portfoliosRouter);

// Published portfolios are plain static files.
app.use('/p', express.static(config.publishedDir, { index: 'index.html', maxAge: '5m' }));

app.use(errorHandler);

app.listen(config.port, () => {
  console.log(`API on http://localhost:${config.port}  (AI ${hasLlm ? 'enabled' : 'disabled: demo mode'})`);
});
