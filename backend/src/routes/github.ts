import { Router } from 'express';
import { asyncHandler } from '../middleware/error.js';
import { fetchGithubProjects } from '../services/githubService.js';

export const githubRouter = Router();

githubRouter.get(
  '/:username/projects',
  asyncHandler(async (req, res) => {
    res.json({ projects: await fetchGithubProjects(String(req.params.username)) });
  }),
);
