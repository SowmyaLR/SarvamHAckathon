<div align="center">

# ✽ StoryRang

### லிங்க் ஒண்ணு. கதை சொல்ல ஆயிரம் வழி!

**One link. A thousand ways to tell the story.**

11 languages · 5 themes · 3 illustrated cards · 1 editable post

[Try the demo](#try-the-demo) · [Create from a link](#create-from-a-link) · [Roadmap](#roadmap)

</div>

---

You found a brilliant GitHub project. You sent the link to your friends. Someone replied…

> **“சரி, இதை வச்சு என்ன பண்ணலாம்?”**<br>
> *Okay, what can we do with it?*

That’s where **StoryRang** comes in. Drop in a public link, pick your audience, and choose how you want to tell the story. Turn a README into a funny Tamil Instagram carousel for students, or give the same project a professional English introduction on LinkedIn.

Choose a standalone social post, three illustrated cards, or both. You get the last word on every line.

## 🎨 A little Tamil, a little wanderlust

Here’s a Tamil remix of *The last bus stop*, the story waiting for you in the demo.

> **எப்பவும் இறங்குற ஸ்டாப்புல இன்னைக்கு இறங்கல.**<br>
> **கடைசி ஸ்டாப் வரைக்கும் போனேன்.**<br>
> **இத்தனை நாளா என் ஊர்ல இவ்வளவு அழகான இடம் இருந்திருக்கே!**

| 🟠 01 · Marigold | 🟢 02 · Lagoon | 🟣 03 · Lilac |
| :--- | :--- | :--- |
| **வழக்கமான பஸ்** | **புதுசா ஒரு தெரு** | **ஒரு சின்ன சந்தேகம்** |
| ஜன்னல் சீட் கிடைச்சது. அவசரமும் இல்ல. | ஒரு டீக்கடை. பக்கத்துல ஒரு பாதை. பாதை முடிஞ்ச இடத்துல ஒரு ஏரி! | நாளைக்கும் இதே பஸ்ல போகலாமா? |

*Same bus. A street I’d never seen. A lake at the end of it. Guess which bus I’m taking tomorrow?*

## Pick your vibe

| You choose | On the menu |
| --- | --- |
| **Language** | Tamil, Telugu, Kannada, Malayalam, Hindi, Bengali, Gujarati, Marathi, Odia, Punjabi, English |
| **Theme** | Funny · Storytelling · Educational · Professional · Did you know? |
| **Creator persona** | Auto · Scene Writer · Observational Comic · Practical Mentor · Builder · Curious Reporter |
| **Audience** | Students · Developers · Founders · Everyone |
| **Platform** | Instagram · LinkedIn · WhatsApp · Any platform |
| **Format** | Text only (TXT) · Text + Image (TXT and PNGs) · Image only (three PNGs with on-card copy) |
| **Palette** | Marigold · Lagoon · Lilac |
| **Illustration style** | Cartoon · Infographic |

**Auto** pairs Storytelling with the Scene Writer, Funny with the Observational Comic, Educational with the Practical Mentor, Professional with the Builder, and Did you know? with the Curious Reporter. Override the voice to try another angle. For example, pair Storytelling with Builder for a developer's decision, or with Scene Writer for a character-driven moment. Click **Generate story** to apply a new voice. A language remix keeps the original voice.

**Cartoon** pairs a character with a picture from the story. **Infographic** shows the three cards as a visual sequence, highlighting the current step. StoryRang suggests pictures by matching keywords in the English draft to 15 original illustrations. Choose **Picture for this card** to change a suggestion. Changing the art is local and costs no tokens.

Edit the caption, tweak each card, and save the post as **TXT**. Download each card as a **1080 × 1080 PNG**. Posting stays in your hands.

Generated cards include a printed source link and a locally generated QR code. Long URLs may be abbreviated in the printed line. Scan the code for the full source address or click **Open original source** in the editor. The offline example has no source link.

## Try the demo

**No API key needed.** Use Python 3.12 and install system fonts for the languages you want to render. From the repository root on macOS or Linux, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open [StoryRang on localhost](http://127.0.0.1:8501). Choose **Card 1 → Edit this card** and try replacing the English title with **வழக்கமான பஸ்**. Switch to **Lagoon** and hit **Save PNG**.

Save your favourites before refreshing the page, loading the example or generating another story. Those actions replace your edits.

## Create from a link

1. Open the sidebar and paste your **Sarvam API key** into the masked field. StoryRang keeps it in the current Streamlit session only. Use **Clear key** to remove it. When the field is blank, the app falls back to `SARVAM_API_KEY` if set in the server environment.
2. Paste a public HTTPS link to a static article, HTML paper, plain text page or GitHub repository with a root `README.md` on its default branch.
3. Pick your language, theme, platform, audience and **Format**. **Generate story** creates a fresh English draft. For another language, [Mayura](https://docs.sarvam.ai/api/api-guides-tutorials/models/mayura) translates the visible copy before you see the result.
4. **Storytelling** posts follow one person through a scene, a problem, a turning point and an ending. The editor checks the writing system, minimum post length and passage numbers. It cannot verify fluency, distinguish languages that share a script, or judge the quality of a story.
5. Optionally enable **Retry once if a complete draft fails checks**. StoryRang requests `reasoning_effort: "none"` and caps Sarvam-105B at 5,000 output tokens per generation, including any retry. It retries only if Sarvam reports enough unused tokens to match the first draft’s length. A retry incurs additional input charges. Truncated drafts are discarded without retrying and the previous preview stays intact.
6. Open **Source & references**. Check names, numbers and claims against the original, especially after editing. Keep the source link in your caption.

### Remix in another language

Change only the language and click **Remix**. The current session keeps the last original English draft and successful translations. Remix skips source fetching and Sarvam-105B. It replaces manual edits, so download them first. If translation fails, retry with Remix to reuse completed parts or switch to English to open the original. Reloading the page or loading the example clears the draft cache.

Each fresh generation sends selected excerpts, the source title and creative settings to [Sarvam Chat Completions](https://docs.sarvam.ai/api/token-factory/chat-completions). Mayura receives only uncached caption text, card titles and bodies in chunks up to 1,000 characters. Translation costs are per character. Professional and Educational use formal translation, other themes use modern colloquial. English skips translation. Editing and exporting happen locally. Only submit material you have permission to share.

## Under the hood

| Module | What it does |
| --- | --- |
| [`sources.py`](sources.py) | Fetches public text and selects numbered excerpts. |
| [`story.py`](story.py) | Asks Sarvam-105B for English copy and checks structure, script and passage numbers. |
| [`translation.py`](translation.py) | Translates the selected output with Mayura and reuses completed translations within the session. |
| [`illustrations.py`](illustrations.py) | Selects and draws cartoon scenes and infographic icons. |
| [`render.py`](render.py) | Combines artwork with multilingual text and exports PNGs locally with Skia. |
| [`app.py`](app.py) | Runs the Streamlit editor, keeps your draft in session and handles downloads. |

<details>
<summary><strong>Source limits and local demo safety</strong></summary>

Run locally only. The app has no authentication or rate limiting.

The fetcher accepts HTTPS on port 443, checks public IPv4 addresses at every redirect, pins the connection IP with TLS hostname verification, and limits redirects and response size. It doesn’t run page scripts, clone repositories, parse PDFs or bypass paywalls.

StoryRang selects up to 18 excerpts of 850 characters each. Long sources can lose context, and untrusted content can mislead the model. A valid passage number tells you where to look. It doesn’t guarantee the passage supports the claim.

</details>

## Roadmap

- **🎙️ Next up for discussion** — narrated reels with Bulbul voiceovers, timed captions and MP4 export.
- **📄 On the wishlist** — scanned papers with Document AI and more illustration templates.

<div align="center">

**அடுத்த கதை எந்த லிங்க்ல இருந்து?** 👀

</div>
