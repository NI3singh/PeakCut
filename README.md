# My Peakcut

My Peakcut is a personal, self-hosted fork of **PeakCut**, adapted for a simple create-once-and-publish-automatically
workflow. It turns long videos and live streams into captioned vertical clips, adds optional opening and ending
videos, and can schedule finished clips to connected social accounts throughout the day.

Paste a YouTube, Twitch or Kick link—or upload a video—and My Peakcut transcribes it, asks an AI to find strong
moments, renders them in 9:16 with captions and a hook, and keeps them ready to preview, download or post.

## About this fork

The original open-source PeakCut was created by **[Haziq Qasmi](https://haziqqasmi.com)**. This repository builds
on that work with personal features, defaults and workflow changes.

- **Original project:** [haziqahmedqasmi/peakcut](https://github.com/haziqahmedqasmi/peakcut)
- **This fork:** [NI3singh/PeakCut](https://github.com/NI3singh/PeakCut)

The customizations below are specific to this fork. They are not necessarily part of the original project, and this
fork is not an official or separately endorsed PeakCut release.

## What I changed

### Automatic daily posting

The biggest addition is an account-wide daily planner on the **Schedule** page. Once enabled, newly finished clips
are scheduled without having to choose a time for each one.

- **A configurable daily allowance.** The default is **10 clips per connected account per day**, finishing by
  **5:00 PM**. Both values can be changed in the dashboard.
- **Only unposted clips are selected.** A clip that has already been attempted is not silently queued again.
- **Newest videos come first.** Clips from the newest source video lead the queue, while clips within that video
  retain their original order. A newer video takes available slots or leads the next batch when today is full.
- **Every connected account is planned separately.** YouTube, Instagram and TikTok each receive their own schedule
  when connected, rather than competing for one shared queue.
- **Posts are spread through the day.** On startup, the remaining automatic posts are re-spread between then and the
  finishing time. There is no bulk catch-up for time when the computer was off.
- **New clips join automatically.** Finishing a render fills any remaining slots for the day; otherwise the clips
  wait for a future day.
- **Manual control stays intact.** Manual posts count toward the daily allowance. Manually moved posts leave the
  automatic planner, and failed or cancelled attempts are left for manual review.

Daily auto-posting is optional. Its configurable allowance is separate from the platform's own upload quotas.

### Built-in YouTube search

A dedicated **YouTube** section removes the need to open YouTube just to find and copy a link.

- Search for videos, podcasts and live broadcasts using the configured YouTube integration.
- See the correct title, description, duration and live status in a clean result list.
- Thumbnails appear only while the pointer is over the thumbnail area; the layout and duration badge stay in place.
- Select a result to send its URL to the **Home** page, ready to clip.
- Nothing plays or starts downloading automatically.

### Clip Assembly

**Settings → Clip Assembly** provides private **Before the clip** and **After the clip** slots for intro and outro
videos.

- Upload MP4, MOV, MKV or WebM templates and enable either slot independently.
- The final order is **intro → original clipped video → outro**.
- Assembly happens as part of rendering, before the clip is shown as finished.
- Previews, downloads, manual posts and automatic posts all use the same assembled video.
- Changing a template affects new and re-made clips only; existing clips and their scheduled posts stay unchanged.

### Clipping capacity and AI reliability

- **No fixed six-clip outcome.** The clips-per-hour setting now scales with the source duration, with at least that
  many clips allowed for shorter videos. The AI can still make fewer when it does not find enough strong moments.
- **More room for careful selection.** Clip-selection requests use higher reasoning and larger output budgets where
  the selected AI provider supports them.
- **Better recovery from empty answers.** Retries and window splitting make long or reasoning-heavy AI responses
  less likely to end a job with “The AI did not answer.”
- **Job-linked diagnostics.** Rotating clipping logs record the failure stage, AI attempts and render progress without
  storing prompts, transcripts or secret keys.

### Posting behavior

- Removed the previous **three-per-day** global, creator and campaign posting caps.
- YouTube uploads use Shorts-oriented metadata and finish the description with:

  ```text
  yt:force=view_Bracket{max}
  ```

### Updates and interface

- **Fork-aware dashboard updates.** **Update now** checks the original upstream repository, merges new upstream work
  into this customized fork, installs changed requirements and restarts when it is safe. Local settings and videos
  are preserved, and an update stops rather than hiding a merge conflict.
- **Custom landing-page scenes.** Hand-drawn stick-figure animations illustrate the product's feature sections.
- **A simpler personal workflow.** YouTube discovery, clip assembly, scheduling and diagnostics are integrated into
  the existing dashboard instead of requiring separate tools.

## Core PeakCut features

These capabilities come from the original project and remain available here:

- **Long-video clipping.** Local speech transcription, AI-selected moments, vertical layouts, word-by-word captions
  and generated hooks and titles.
- **Live clipping.** Record a Twitch or Kick stream into a rolling buffer and find highlights while it is running.
- **Creator workspaces.** Keep channels, clip settings, posting rules and activity separate for each creator.
- **Flexible AI providers.** Gemini, OpenAI, Grok, Groq, OpenRouter, Claude, DeepSeek, Mistral, hosted open models,
  LM Studio, Ollama and custom OpenAI-compatible endpoints.
- **Local or multi-user use.** A private local dashboard needs no sign-in; optional accounts add email or Google
  sign-in and an admin area for a shared server.
- **Downloads and connected posting.** Keep clips locally or publish them to YouTube, Instagram and TikTok after the
  one-time developer setup described in [DEPLOY.md](DEPLOY.md#connecting-youtube-instagram-and-tiktok).

## Quick start

### Requirements

- Python 3.10 or newer
- `ffmpeg`
- An AI provider and model for selecting moments and writing post text

Install `ffmpeg` with `winget install Gyan.FFmpeg` on Windows, `brew install ffmpeg` on macOS, or
`sudo apt install ffmpeg` on Debian/Ubuntu.

Use a short, permanent folder such as `C:\peakcut` on Windows or `~/peakcut` on macOS/Linux. Avoid temporary or
assistant workspaces: they may be cleaned up, and long Windows paths can prevent the speech library from loading.

```bash
git clone https://github.com/NI3singh/PeakCut.git peakcut
cd peakcut
python -m pip install -r requirements.txt
cp .env.example .env
python -m studio.server
```

On Windows, use `copy .env.example .env` instead of `cp`. Use `py` in place of `python` if that is how Python is
installed on your machine.

The English speech model downloads automatically on first start (about 480 MB). To fetch it ahead of time:

```bash
python -m studio.fetch_model
```

Open **http://127.0.0.1:8765**. With accounts disabled, the dashboard opens directly without a sign-in screen.

## First-time setup

1. **Choose the AI.** Open **AI** in the sidebar, select a provider, find a model, enter its key and choose
   **Save and test**. The key is stored in the local data folder and is not shown again.
2. **Connect posting accounts.** Open **Settings → Connected apps** and follow the one-time setup in
   [DEPLOY.md](DEPLOY.md#connecting-youtube-instagram-and-tiktok).
3. **Add opening or ending videos.** Open **Settings → Clip Assembly**, upload the templates and enable the slots
   you want.
4. **Enable the daily planner.** Open **Schedule**, turn on **Schedule automatically**, then set the clips per
   account and finishing time.
5. **Create clips.** Paste a link on **Home**, upload a file, or choose a result from **YouTube**. Finished clips
   enter the enabled posting plan automatically.

The server must be running for rendering, recording and posting. If the computer is switched off, scheduled work
waits. Start My Peakcut again the next morning and it builds that day's remaining schedule without rushing through
missed posts all at once.

## AI and speech settings

The easiest AI setup is through the dashboard. Environment variables are also supported:

```ini
PEAKCUT_AI_PROVIDER=gemini
PEAKCUT_AI_MODELS=gemini-2.5-flash
PEAKCUT_AI_KEY=your-key-here
```

`PEAKCUT_AI_MODELS` accepts several comma-separated model IDs as fallbacks. Dashboard settings take priority over
`.env`. AI usage and token counts are available on the **AI usage** page.

Speech-to-text runs locally and does not use the selected chat provider. English is included; the Arabic speech
model (about 107 MB) can be installed through **Settings → Speech models** or with:

```bash
python -m studio.fetch_model ar
```

## Configuration and data

Settings normally live in `.env`; [`.env.example`](.env.example) documents the available options.

| Setting | Purpose |
|---|---|
| `PEAKCUT_AI_PROVIDER`, `PEAKCUT_AI_MODELS`, `PEAKCUT_AI_KEY` | AI provider, model fallbacks and key |
| `PEAKCUT_ACCOUNTS` | Set to `1` before exposing the app to other users |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Google sign-in, YouTube search and YouTube posting |
| `PEAKCUT_DATA` | Optional location for videos, clips, settings and the database |
| `PEAKCUT_UPDATE_CHECK` | Set to `0` to disable GitHub update checks |
| `PEAKCUT_SMTP_*`, `PEAKCUT_MAIL_FROM` | Optional account confirmation and password emails |

By default, everything is kept in `data/`: source videos, rendered clips, recordings, creator settings, connected
account state and speech models. **Settings → Storage** shows the active folder and can move it to another drive.

`.env`, `secrets/` and user data are ignored by git. Never commit API keys, OAuth tokens or personal videos.

## Updating

For normal use, press **Update now** when the dashboard reports an upstream update, or enable automatic updates in
**Settings → Updates**. The updater waits for active rendering and recording to finish and keeps the previous version
if the updated app cannot start.

To merge upstream changes manually:

```bash
git fetch upstream
git merge upstream/main
python -m pip install -r requirements.txt
python -m studio.server
```

If the `upstream` remote is not configured yet, add it once:

```bash
git remote add upstream https://github.com/haziqahmedqasmi/peakcut.git
```

Resolve any reported merge conflicts before restarting. Updates do not intentionally replace `.env`, `storage.json`
or the `data` folder.

## Deployment

For a private computer, `python -m studio.server` is enough. For a shared server, enable accounts and follow
[DEPLOY.md](DEPLOY.md) for Docker, PostgreSQL and HTTPS:

```bash
docker compose up -d --build
```

Do not expose the no-sign-in local mode directly to the internet.

## Tests

Run the test suite after changes to `studio/`:

```bash
python tests/run.py
```

It starts a throwaway copy on a spare port with an empty temporary data folder. No AI keys are needed, and real
videos, clips and settings are not touched.

## Project map

| Path | What it contains |
|---|---|
| `studio/server.py` | Web routes and request checks |
| `studio/jobs.py` | Video pipeline and fair processing queue |
| `studio/brain.py`, `studio/ai.py` | Clip prompts and AI provider communication |
| `studio/posting.py` | Manual posting and the automatic daily planner |
| `studio/bumpers.py` | Clip Assembly templates and switches |
| `studio/render.py` | Cutting, layouts, captions and final rendering |
| `studio/cliplog.py` | Rotating clipping and AI diagnostics |
| `studio/updates.py` | Upstream update checks and safe installation |
| `web/` | Plain HTML, CSS and JavaScript; no frontend build step |
| `tests/` | Automated tests using temporary data |

[AGENTS.md](AGENTS.md) contains additional contributor and AI-assistant guidance.

## Security and responsible use

- Local mode listens on `127.0.0.1`; enable `PEAKCUT_ACCOUNTS=1` before other people can reach the server.
- Passwords use salted scrypt hashes. Session tokens are stored hashed, and cookies are HTTP-only.
- Routes derive the current user from the session, not from request data.
- Video metadata and transcripts are treated as untrusted input when shown or sent to an AI.
- Only clip content you own or have permission to use, and follow the terms of the sites you download from and post to.

Report security problems privately through the repository's security advisories rather than in a public issue.

## Licence and credits

The code is available under the [MIT Licence](LICENSE), inherited from the original PeakCut project. My Peakcut
retains the upstream copyright and licence notices.

Caption fonts in `studio/fonts/`—Anton, Archivo Black and Poppins—use the SIL Open Font License; their licence files
are included beside the fonts. Speech transcription uses NVIDIA's Parakeet and FastConformer models under
CC-BY-4.0, through `sherpa-onnx`.

The MIT licence covers the code, not the PeakCut name or logo. See [TRADEMARKS.md](TRADEMARKS.md) for the upstream
trademark terms.
