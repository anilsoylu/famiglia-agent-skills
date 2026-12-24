# Images and clips

The user picks the source. Don't choose a paid one for them, and don't switch providers when one fails: ask.

| Source | Key | Notes |
|---|---|---|
| The user's photos and real app screens | none | Best for trust. Ask for originals, not screenshots of posts |
| The agent's own image tool | none | Use it if the agent has one; put `ai_generated: true` in `post.json` yourself |
| Gemini, OpenAI, OpenRouter, fal | `GEMINI_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `FAL_KEY` | `scripts/generate_media.py image --provider …` |
| fal, video | `FAL_KEY` | `scripts/generate_media.py clip --provider fal --model …` |

The user sets the key in their own shell. Never ask for it in the chat or write it to a file in the project.

`scripts/generate_media.py` prints the request and the price page unless `--live` is given. Before the first live call, open the
price page and tell the user the number of images and the cost. Model names change; if a default is gone, take the
current one from the provider's docs and pass `--model`.

## Prompts

- End each one with: no text, letters, numbers, logos, watermark or app interface anywhere. Words are added in the page.
- Describe a photo someone would really take: place, light, camera height, what is slightly wrong with it. Ask for
  real skin, uneven light and an imperfect angle; "professional", "stunning" and "8k" produce the glossy look people
  scroll past.
- About 1080 px wide is enough. The platforms compress it anyway.
- The picture must not contradict its line. If the text says "green jacket", the jacket is green. If you can't match them,
  rewrite the line.
- Real app screens only. Never let a model draw the app's interface.

## A recurring AI person

Useful when the same face should return. It is a fictional character: don't base it on a real person, don't give it
personal results, and label the posts as AI.

1. Generate one reference: whole face visible, two or three distinctive features written down word for word.
2. Make each further picture from **that** file with `--ref`. Editing an edited picture adds up small changes until the
   face is someone else.
3. Make about 6 scenes without text and reuse them. New words cost nothing; new faces cost money.
4. Don't open two posts on the same day with the same picture.
5. Before showing a set, compare every face with the reference.

## Clips

Use a clip for a moment that code can't draw and nobody can film: 3 to 5 seconds, one action, from a start image you
already approved. Prices are per second and differ several times over between models, so `--model` is required. Look for
current image-to-video models at https://fal.ai/models and read the price on the model's page. Expect some
attempts to fail and budget for them. Watch hands, text and objects that pass through each other.
