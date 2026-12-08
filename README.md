# ATP YouTube Automation

Free-first GitHub Actions workflow for Hindi/English YouTube Shorts.

Channel: https://www.youtube.com/@atp-r4d

## Workflows

- **Daily Shorts Idea Pack** creates the daily topic, hook, script and metadata.
- **Generate Daily Short Video** renders a vertical 9:16 MP4 with illustrated scene cards, a small motion effect, Hindi narration (eSpeak NG) and on-screen captions.

## Generate a video

1. Open the repository's **Actions** tab.
2. Select **Generate Daily Short Video**.
3. Press **Run workflow** once.
4. Wait for the run to finish successfully.
5. Open that run and download the artifact **atp-daily-short-video**.
6. Review the MP4 before publishing it manually through YouTube Studio.

The workflow also runs daily at 09:15 IST.

## Honest limitations

This is a free, programmatic video renderer—not a text-to-cinematic-AI-video model. It creates an original animated illustrated short with narration and captions. It does not call a paid video API, does not guarantee viral views, and does not upload to YouTube. More realistic AI-generated moving scenes require a separate video model/provider and may have usage limits or costs.

## Safety and permissions

Never commit passwords, OAuth secrets, access tokens or refresh tokens. Any future YouTube upload integration must use the channel owner's explicit Google authorization. Review every video before publishing.
