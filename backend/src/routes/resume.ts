import { Router } from 'express';
import multer from 'multer';
import { asyncHandler, HttpError } from '../middleware/error.js';
import { extractResumeText, structureResume } from '../services/resumeParser.js';

const upload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: 5 * 1024 * 1024 },
  fileFilter: (_req, file, cb) => cb(null, /\.(pdf|docx|txt)$/i.test(file.originalname)),
});

export const resumeRouter = Router();

resumeRouter.post(
  '/parse',
  upload.single('file'),
  asyncHandler(async (req, res) => {
    if (!req.file) throw new HttpError(400, 'Upload a PDF, DOCX or TXT resume (5 MB max).');
    let text: string;
    try {
      text = await extractResumeText(req.file);
    } catch {
      throw new HttpError(422, 'That file could not be read. Try exporting it again as a PDF or DOCX.');
    }
    try {
      res.json({ resume: await structureResume(text) });
    } catch (err) {
      throw new HttpError(422, err instanceof Error ? err.message : 'Could not read that resume.');
    }
  }),
);
