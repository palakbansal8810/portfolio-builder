import OpenAI from 'openai';
import { config } from '../config.js';

// One shared client. The OpenAI SDK talks to Groq (or any OpenAI-compatible API) via baseURL.
export const llm = new OpenAI({ apiKey: config.llmKey || 'unset', baseURL: config.llmBaseUrl });
