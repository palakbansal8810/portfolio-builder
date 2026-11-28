import { useEffect, useRef, useState, type DragEvent, type FormEvent } from 'react';
import { api } from '../lib/api';
import { usePortfolioStore } from '../store/usePortfolioStore';
import type { GitHubProfile, LinkedInProfile, ParsedResume, ResumeProject } from '../types/resume';

type FetchState = 'idle' | 'loading' | 'done' | 'warn' | 'error';

const emptyResume = (): ParsedResume => ({
  name: '',
  headline: '',
  email: '',
  location: '',
  summary: '',
  experience: [],
  education: [],
  skills: [],
  projects: [],
  links: [],
});

export function UploadPanel() {
  const begin = usePortfolioStore((s) => s.begin);
  const [file, setFile] = useState<File | null>(null);
  const [github, setGithub] = useState('');
  const [linkedin, setLinkedin] = useState('');
  const [photoUrl, setPhotoUrl] = useState('');
  const [status, setStatus] = useState<'idle' | 'working'>('idle');
  const [step, setStep] = useState('');
  const [error, setError] = useState('');
  const [over, setOver] = useState(false);

  const [resumeState, setResumeState] = useState<FetchState>('idle');
  const [ghState, setGhState] = useState<FetchState>('idle');
  const [liState, setLiState] = useState<FetchState>('idle');
  const [ghData, setGhData] = useState<{ profile: GitHubProfile; projects: ResumeProject[] } | null>(null);
  const [liData, setLiData] = useState<LinkedInProfile | null>(null);
  const [agentTarget, setAgentTarget] = useState<'resume' | 'github' | 'linkedin' | 'photo' | 'submit' | null>(null);
  const [cursorPos, setCursorPos] = useState<{ x: number; y: number } | null>(null);
  const uploadRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (status !== 'working' || !agentTarget || !uploadRef.current) {
      setCursorPos(null);
      return;
    }
    const root = uploadRef.current;
    const el = root.querySelector(`[data-agent-target="${agentTarget}"]`) as HTMLElement | null;
    if (!el) return;
    const rRoot = root.getBoundingClientRect();
    const rEl = el.getBoundingClientRect();
    setCursorPos({
      x: Math.max(16, rEl.left - rRoot.left + Math.min(rEl.width * 0.5, 160)),
      y: Math.max(16, rEl.top - rRoot.top + Math.min(rEl.height * 0.5, 36)),
    });
  }, [status, agentTarget, step]);

  const pick = (f: File | undefined) => {
    if (!f) return;
    if (!/\.(pdf|docx|txt)$/i.test(f.name)) return setError('Please choose a PDF, DOCX or TXT file.');
    if (f.size > 5 * 1024 * 1024) return setError('That file is over 5 MB.');
    setError('');
    setFile(f);
  };

  const onDrop = (e: DragEvent) => {
    e.preventDefault();
    setOver(false);
    pick(e.dataTransfer.files[0]);
  };

  const pickPhoto = async (f: File | undefined) => {
    if (!f) return;
    if (!/^image\/(png|jpeg|webp|gif)$/i.test(f.type)) return setError('Please choose a PNG, JPG, WEBP or GIF image.');
    if (f.size > 5 * 1024 * 1024) return setError('Photo must be under 5 MB.');
    setError('');
    try {
      const { url } = await api.uploadPhoto(f);
      setPhotoUrl(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not upload photo.');
    }
  };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const ghUser = github.trim().replace(/^@/, '');
    const liInput = linkedin.trim();
    if (!file && !ghUser && !liInput) {
      return setError('Add your resume, a GitHub username, or a LinkedIn profile.');
    }

    setStatus('working');
    setError('');
    setGhData(null);
    setLiData(null);
    setResumeState(file ? 'loading' : 'idle');
    setGhState(ghUser ? 'loading' : 'idle');
    setLiState(liInput ? 'loading' : 'idle');

    try {
      let resume = emptyResume();
      if (file) {
        setAgentTarget('resume');
        setStep('Reading your resume…');
        resume = (await api.parseResume(file)).resume;
        setResumeState('done');
      }

      let projects: ResumeProject[] = [];
      let fetchedGh: { profile: GitHubProfile; projects: ResumeProject[] } | null = null;
      let fetchedLi: LinkedInProfile | null = null;

      if (ghUser) {
        setAgentTarget('github');
        setStep(`Fetching GitHub data for @${ghUser}…`);
        try {
          fetchedGh = await api.githubProfile(ghUser);
          setGhData(fetchedGh);
          projects = fetchedGh.projects;
          setGhState('done');
        } catch {
          setGhState('error');
        }
      }

      if (liInput) {
        setAgentTarget('linkedin');
        setStep('Fetching LinkedIn profile…');
        try {
          fetchedLi = await api.linkedinProfile(liInput);
          setLiData(fetchedLi);
          setLiState(fetchedLi.blocked ? 'warn' : 'done');
        } catch {
          setLiState('error');
        }
      }

      // Merge GitHub + LinkedIn details into resume when fields are missing
      if (fetchedLi) {
        resume.name = resume.name || fetchedLi.name;
        resume.headline = resume.headline || fetchedLi.headline;
        resume.summary = resume.summary || fetchedLi.summary;
        resume.location = resume.location || fetchedLi.location;
        if (fetchedLi.url && !resume.links.some((l) => l.url === fetchedLi!.url)) {
          resume.links = [...resume.links, { label: 'LinkedIn', url: fetchedLi.url }];
        }
      }
      if (fetchedGh?.profile) {
        const gp = fetchedGh.profile;
        resume.name = resume.name || gp.name || gp.username;
        resume.summary = resume.summary || gp.bio;
        resume.location = resume.location || gp.location;
        if (gp.html_url && !resume.links.some((l) => l.url === gp.html_url)) {
          resume.links = [...resume.links, { label: 'GitHub', url: gp.html_url }];
        }
        if (gp.blog && /^https?:\/\//i.test(gp.blog) && !resume.links.some((l) => l.url === gp.blog)) {
          resume.links = [...resume.links, { label: 'Website', url: gp.blog }];
        }
      }

      if (photoUrl.trim()) {
        setAgentTarget('photo');
        setStep('Preparing your portrait…');
      }
      setAgentTarget('submit');
      setStep('Setting up your workspace…');
      const { id } = await api.createPortfolio(resume);
      begin(
        id,
        resume,
        projects,
        {
          github: fetchedGh?.profile ?? null,
          githubProjects: projects,
          linkedin: fetchedLi,
        },
        photoUrl.trim() || null,
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong. Please try again.');
      setStatus('idle');
    }
  };

  return (
    <div className="upload" ref={uploadRef}>
      {status === 'working' && cursorPos && (
        <div
          className="agent-cursor clicking"
          style={{ transform: `translate3d(${cursorPos.x}px, ${cursorPos.y}px, 0)` }}
          aria-hidden="true"
        >
          <svg className="agent-pointer" width="22" height="22" viewBox="0 0 24 24" fill="none">
            <path d="M4 3L20 11.5L12.5 13.8L9.5 21L4 3Z" fill="#0f766e" stroke="#ffffff" strokeWidth="2" strokeLinejoin="round" />
          </svg>
          <span className="agent-cursor-ripple" />
          <span className="agent-cursor-tag">{step}</span>
        </div>
      )}
      <section className="upload-copy">
        <p className="eyebrow">Portfolio Builder</p>
        <h1>Hand over your links or resume. Watch an AI agent build it live.</h1>
        <p>
          Pulls your projects and profile from GitHub, LinkedIn, and your resume—then builds your portfolio like a
          computer-use agent right before your eyes.
        </p>

        {(resumeState !== 'idle' || ghState !== 'idle' || liState !== 'idle') && (
          <div className="fetch-feed" aria-live="polite">
            {resumeState !== 'idle' && (
              <div className={`fetch-card state-${resumeState}`}>
                <div className="fetch-card-head">
                  <strong>Resume</strong>
                  <span>{resumeState === 'loading' ? 'Parsing…' : 'Parsed'}</span>
                </div>
                {file && <p className="fetch-meta">{file.name}</p>}
              </div>
            )}

            {ghState !== 'idle' && (
              <div className={`fetch-card state-${ghState}`}>
                <div className="fetch-card-head">
                  <strong>GitHub</strong>
                  <span>
                    {ghState === 'loading' ? 'Fetching…' : ghState === 'done' ? `${ghData?.projects.length ?? 0} repos` : 'Unavailable'}
                  </span>
                </div>
                {ghData && (
                  <div className="fetch-profile">
                    {ghData.profile.avatar_url && <img src={ghData.profile.avatar_url} alt={ghData.profile.username} />}
                    <div>
                      <div className="fetch-name">{ghData.profile.name || `@${ghData.profile.username}`}</div>
                      {ghData.profile.bio && <p className="fetch-meta">{ghData.profile.bio}</p>}
                    </div>
                  </div>
                )}
              </div>
            )}

            {liState !== 'idle' && (
              <div className={`fetch-card state-${liState}`}>
                <div className="fetch-card-head">
                  <strong>LinkedIn</strong>
                  <span>
                    {liState === 'loading'
                      ? 'Fetching…'
                      : liState === 'done'
                        ? 'Fetched'
                        : liState === 'warn'
                          ? 'Link saved'
                          : 'Unavailable'}
                  </span>
                </div>
                {liData && (
                  <p className="fetch-meta">
                    {liData.name ? `${liData.name}${liData.headline ? ` · ${liData.headline}` : ''}` : liData.message}
                  </p>
                )}
              </div>
            )}
          </div>
        )}
      </section>

      <form className="upload-card" onSubmit={submit}>
        <label
          data-agent-target="resume"
          className={`drop${over ? ' over' : ''}${file ? ' has-file' : ''}${agentTarget === 'resume' && status === 'working' ? ' agent-focus' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setOver(true); }}
          onDragLeave={() => setOver(false)}
          onDrop={onDrop}
        >
          <input type="file" accept=".pdf,.docx,.txt" onChange={(e) => pick(e.target.files?.[0])} />
          <strong>{file ? file.name : 'Drop your resume here'}</strong>
          <span>{file ? 'Click to choose a different file' : 'PDF, DOCX or TXT, up to 5 MB (optional if using links)'}</span>
        </label>

        <label data-agent-target="github" className={`field${agentTarget === 'github' && status === 'working' ? ' agent-focus' : ''}`}>
          <span>GitHub username <em>(optional)</em></span>
          <input type="text" value={github} onChange={(e) => setGithub(e.target.value)} placeholder="octocat" autoComplete="off" spellCheck={false} />
        </label>

        <label data-agent-target="linkedin" className={`field${agentTarget === 'linkedin' && status === 'working' ? ' agent-focus' : ''}`}>
          <span>LinkedIn profile URL or username <em>(optional)</em></span>
          <input type="text" value={linkedin} onChange={(e) => setLinkedin(e.target.value)} placeholder="https://linkedin.com/in/your-handle" autoComplete="off" spellCheck={false} />
        </label>

        <div data-agent-target="photo" className={`field${agentTarget === 'photo' && status === 'working' ? ' agent-focus' : ''}`}>
          <span>Your photo <em>(optional — URL or upload)</em></span>
          <div className="photo-row">
            <input
              type="text"
              value={photoUrl}
              onChange={(e) => setPhotoUrl(e.target.value)}
              placeholder="https://example.com/photo.jpg"
              autoComplete="off"
              spellCheck={false}
            />
            <label className="btn photo-upload-btn">
              Upload
              <input type="file" accept="image/png,image/jpeg,image/webp,image/gif" hidden onChange={(e) => pickPhoto(e.target.files?.[0])} />
            </label>
          </div>
          {photoUrl && (
            <div className="photo-preview">
              <img src={photoUrl} alt="Selected portrait" />
              <button type="button" className="btn btn-quiet" onClick={() => setPhotoUrl('')}>Remove</button>
            </div>
          )}
        </div>

        {error && <p className="form-error" role="alert">{error}</p>}
        <button data-agent-target="submit" type="submit" className="btn btn-primary btn-wide" disabled={status === 'working'}>
          {status === 'working' ? step : 'Build my portfolio'}
        </button>
        <p className="fine">Tip: If LinkedIn blocks public scraping, export your LinkedIn profile as PDF and drop it above.</p>
      </form>
    </div>
  );
}
