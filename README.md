# ATP YouTube Automation

A free-first workflow for planning YouTube Shorts in Hindi and English.

Channel: https://www.youtube.com/@atp-r4d

## What this starter does
- Generates a daily Shorts idea pack with a hook, short script, title, description and hashtags.
- Runs from GitHub Actions on a daily schedule and can also be started manually.
- Keeps publishing manual until the channel owner explicitly connects and authorizes YouTube.

## Setup
1. Open the **Actions** tab and enable workflows if GitHub asks.
2. Run **Daily Shorts Idea Pack** manually once to test it.
3. Open the run and download the generated artifact named `shorts-idea-pack`.

## Important limitations
This starter does not generate a finished video, access private channel analytics, or upload videos. Those require separate video-generation tooling and explicit Google/YouTube OAuth authorization. No paid VidIQ account is required for this basic idea-pack workflow.

## Security
Never commit passwords, OAuth client secrets, access tokens, or refresh tokens. Store any future credentials only in GitHub Actions secrets. Review every video before publishing.
