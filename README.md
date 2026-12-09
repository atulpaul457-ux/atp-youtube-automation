# ATP YouTube Automation

Free-first GitHub Actions pipeline for original Hindi YouTube Shorts.

Channel: https://www.youtube.com/@atp-r4d

## Daily automation

The **Generate Daily Short Video** workflow runs every day at **09:15 IST** and also runs when the story/rendering source or its workflow is changed on the main branch.

Each run:
1. Selects an original Hindi story from the built-in rotating story library based on the calendar date.
2. Generates a Hindi hook, narration script, six scene captions, title, description, hashtags, tags and JSON metadata.
3. Draws six distinct illustrated scene cards using a recurring cartoon character.
4. Produces Hindi eSpeak narration, a vertical 9:16 MP4, a landscape thumbnail and an SRT subtitle file.
5. Uploads all outputs as the **atp-daily-short-publishing-pack** artifact, retained for 7 days.

## Outputs

- `output/atp-daily-short.mp4` — 42-second, 720x1280, 25 FPS video with Hindi audio.
- `output/thumbnail.jpg` — generated landscape thumbnail artwork.
- `output/captions-hi.srt` — editable Hindi subtitle file.
- `output/daily-shorts-idea-pack.md` — readable publishing copy and metadata.
- `output/daily-short.json` — structured story and publishing metadata.

## Where to get the daily pack

Open the repository's **Actions** tab, choose the latest successful **Generate Daily Short Video** run, and download the artifact named **atp-daily-short-publishing-pack**. The workflow runs on its own schedule; manual runs are optional.

## Publishing and account access

The workflow does **not** publish to YouTube automatically. Automatic publishing requires the channel owner to authorize a Google OAuth application and provide the appropriate credentials/secrets. No passwords or tokens should be committed to this repository. Until that authorization is deliberately configured, review the video and publish it through YouTube Studio.

## Honest limitations

This is a free programmatic illustrated-video renderer, not a cinematic AI video generator. It creates illustrated scene cards, Hindi synthetic narration and captions. It does not use paid video APIs, guarantee views or subscribers, or analyze private channel analytics. The built-in story library rotates original templates; it does not perform live trend research or generate unlimited new plots.

Always review narration pronunciation, story quality, thumbnail and video before publishing. Use only music and visuals you have permission to use.
