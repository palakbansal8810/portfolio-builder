import 'dotenv/config';
import path from 'node:path';

const port = Number(process.env.PORT ?? 4000);

export const config = {
  port,
  clientOrigin: process.env.CLIENT_ORIGIN ?? 'http://localhost:5173',
  publicBaseUrl: process.env.PUBLIC_BASE_URL ?? `http://localhost:${port}`,
  // Groq exposes an OpenAI-compatible API. Any OpenAI-compatible provider works by changing these three values.
  llmKey: process.env.GROQ_API_KEY ?? '',
  llmBaseUrl: process.env.LLM_BASE_URL ?? 'https://api.groq.com/openai/v1',
  llmModel: process.env.GROQ_MODEL ?? 'openai/gpt-oss-120b',
  githubToken: process.env.GITHUB_TOKEN ?? '',
  buildStepDelayMs: Number(process.env.BUILD_STEP_DELAY_MS ?? 450),
  dataDir: path.resolve(process.cwd(), 'data'),
  publishedDir: path.resolve(process.cwd(), 'published'),
};

export const hasLlm = config.llmKey.length > 0;
