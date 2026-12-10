# ATP YouTube Automation

Free-first GitHub Actions pipeline for the ATP Shorts channel: https://www.youtube.com/@atp-r4d

## Daily video workflow

**Generate Daily Short Video** runs at 09:15 IST each day and on relevant source changes.

Each run:
1. Fetches public Google Trends India search topics (best-effort; fallback is recorded if the feed is unavailable).
2. Selects an original Hindi story from the built-in date-rotating story library.
3. Creates a Hindi hook, narration, six scene captions, title, description, hashtags, tags and JSON metadata.
4. Draws six illustrated 9:16 scenes, with multiple distinct supporting characters in group scenes and a slow zoom camera effect.
5. Creates Hindi synthetic narration, a 42-second 720x1280 MP4 at 25 FPS, thumbnail and SRT subtitles.
6. Uploads a complete artifact retained for 7 days.

### Artifact files

- `atp-daily-short.mp4` — rendered video.
- `thumbnail.jpg` — landscape thumbnail.
- `captions-hi.srt` — editable Hindi subtitles.
- `daily-shorts-idea-pack.md` — title, script, description and publishing notes.
- `daily-short.json` — structured metadata.
- `trending-topics-in.md/json` — live India search-topic snapshot when the public feed is reachable.

Open the repository's Actions tab, choose the latest successful **Generate Daily Short Video** run, and download **atp-daily-short-publishing-pack**.

## YouTube upload workflow (manual and opt-in)

A separate **Upload Latest Short to YouTube** workflow exists. It is deliberately manual and defaults to **private** visibility.

It requires the channel owner to:
1. Create/authorize a Google OAuth client for the YouTube Data API.
2. Add a valid OAuth user token JSON as the repository Actions secret `YOUTUBE_TOKEN_JSON`.
3. Run the upload workflow manually and supply the successful source run ID.
4. Review the resulting private upload before changing its visibility in YouTube Studio.

Public uploads are blocked unless the repository variable `ALLOW_PUBLIC_UPLOAD` is explicitly set to `yes`. Never put OAuth tokens, passwords or API secrets in source files or chat. No YouTube account is connected by this repository change alone.

## Cinematic 3D target brief

A separate Hindi production brief for the requested cinematic 3D animal-story style is available at [docs/CINEMATIC_3D_SHORTS_PROMPT_PACK_HI.md](docs/CINEMATIC_3D_SHORTS_PROMPT_PACK_HI.md). It includes character continuity notes, six connected clip prompts, Hindi dialogue, audio direction, and export/review requirements. This is a prompt/production brief, not generated 3D footage.

## Honest limitations

- The current renderer is procedural 2D animation, not cinematic AI-generated 3D footage. It does not provide realistic 3D animal characters or true dialogue lip-sync. The separate 3D brief documents the target but does not generate the footage.
- The story selection rotates a finite library of original templates; it is not unlimited creative generation.
- Google Trends is a search-interest signal, not YouTube view analytics or a guarantee of virality. Feed access can fail.
- The workflow does not read private channel analytics, guarantee views/subscribers, or publish videos automatically.
- Hindi dialogue/narration is synthetic TTS, not recorded human performance. Review voice identity, pronunciation, timing and synchronization before publishing; the existing render is not equivalent to character-specific cinematic voice acting.
- YouTube upload requires owner-authorized OAuth credentials and is not active until those are configured.

Review every video and its metadata before publication. Use only media you have permission to use.
