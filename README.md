<div align="center">

<img src="assets/storyrang-logo.png" alt="StoryRang" width="380" />

# StoryRang

### லிங்க் ஒண்ணு. கதை சொல்ல ஆயிரம் வழி!

**One link. A thousand ways to tell the story.**

11 languages · 5 themes · Editable posts · Illustrated carousels · Narrated short videos

**[🚀 Try StoryRang live](https://storyrang.streamlit.app/)** · [Architecture](#architecture) · [Sarvam AI integration](#how-we-use-sarvam-ai) · [Video engineering](#from-text-to-a-narrated-video) · [Run locally](#run-locally)

Built for the Sarvam hackathon · Python · Streamlit · Sarvam AI · Skia · FFmpeg

</div>

---

## Why StoryRang?

You found a brilliant GitHub project. You sent the link to your friends. Someone replied…

> **“சரி, இதை வச்சு என்ன பண்ணலாம்?”**  
> *Okay, what can we do with it?*

A link can contain a wonderful idea, but a link alone rarely tells a story. Technical information may be difficult to understand, especially when the audience is unfamiliar with the subject or more comfortable in another language. Creating a compelling post, designing illustrations, translating the copy and recording a video usually means switching between several tools.

StoryRang brings these steps into one adaptive creator workspace. Share a public link, write your thoughts or record a voice note. Choose how you want to communicate, who you want to reach and which language they speak. Create an editable social post, a three-card illustrated carousel or a narrated vertical video.

The goal is not just to translate information. It is to make information relatable through storytelling, visual communication and speech in Indian languages, while keeping the creator in control of what gets published.

## A little Tamil, a little wanderlust

An illustrative story, *The last bus stop*, shows the kind of regional-language storytelling we want to enable:

> **எப்பவும் இறங்குற ஸ்டாப்புல இன்னைக்கு இறங்கல.**  
> **கடைசி ஸ்டாப் வரைக்கும் போனேன்.**  
> **இத்தனை நாளா என் ஊர்ல இவ்வளவு அழகான இடம் இருந்திருக்கே!**

| 01 · Marigold | 02 · Lagoon | 03 · Lilac |
| :--- | :--- | :--- |
| **வழக்கமான பஸ்** | **புதுசா ஒரு தெரு** | **ஒரு சின்ன சந்தேகம்** |
| ஜன்னல் சீட் கிடைச்சது. அவசரமும் இல்ல. | ஒரு டீக்கடை. பக்கத்துல ஒரு பாதை. பாதை முடிஞ்ச இடத்துல ஒரு ஏரி! | நாளைக்கும் இதே பஸ்ல போகலாமா? |

*Same bus. A street I'd never seen. A lake at the end of it. Guess which bus I'm taking tomorrow?*

This static example gives visitors a taste of the output before they try live generation.

## Try the live application

**[Open StoryRang on Streamlit Community Cloud](https://storyrang.streamlit.app/)**

1. Open the sidebar and enter your own Sarvam API key in the masked field.
2. Paste a public HTTPS link, enter your thoughts, or record/upload a short voice note. A link is optional for personal stories.
3. Choose the language, theme, platform and output format. Use the advanced settings to select intent, perspective, audience and creator persona.
4. Click **Create my story**. The workspace adapts from a creation form to an output preview.
5. Edit the post or card text, change the illustration and palette, or select **Short video** and explicitly generate the narrated video.
6. Download your work. Check source references and review the language before publishing.

### Pick your vibe

| You choose | Options |
| --- | --- |
| Language | Tamil, Telugu, Kannada, Malayalam, Hindi, Bengali, Gujarati, Marathi, Odia, Punjabi, English |
| Theme | Funny · Storytelling · Educational · Professional · Did you know? |
| Creator persona | Auto · Scene Writer · Observational Comic · Practical Mentor · Builder · Curious Reporter |
| Audience | Students · Developers · Founders · Everyone |
| Platform | Instagram · LinkedIn · WhatsApp · Any platform |
| Communication goal | Auto-detect or explicit intent, including knowledge sharing, product launch, personal journey and thought leadership |
| Perspective | Neutral, creator/founder, reader/learner, independent reviewer, educator or personal experience |
| Output | Text only · Text + Image · Image only · Short video |
| Palette | Marigold · Lagoon · Lilac |
| Carousel illustration | Cartoon · Infographic |

Auto persona maps the selected theme to an appropriate writing voice. Storytelling uses a Scene Writer; Funny uses an Observational Comic; Educational uses a Practical Mentor; Professional uses a Builder; Did you know? uses a Curious Reporter. These are prompt-level creative choices, not separate fine-tuned models.

## Why Bring Your Own Key (BYOK)?

StoryRang is a public hackathon prototype built with a limited development credit allocation. A single generation can involve an LLM request, optional intent classification, multiple translations and several text-to-speech requests. An unrestricted shared API key would make the developer's credits vulnerable to accidental or excessive usage and could make the demo unavailable to subsequent reviewers.

We chose **Bring Your Own Key** to keep the application accessible without embedding or distributing the developer's Sarvam credentials.

| Decision | Reason |
| --- | --- |
| User supplies a Sarvam API key | Each user operates against their own account, available credits and product access. |
| Masked input in the sidebar | Avoid displaying the key in the normal interface. |
| Session-scoped key | The application keeps the entered key in Streamlit session state rather than intentionally writing it to a database or source file. |
| Explicit generation actions | Paid operations are initiated by creation, localization, refinement, transcription or video generation actions, not ordinary visual editing. |
| Clear key | Removes the entered session key. It does not revoke the key at Sarvam or erase previously generated outputs. |
| Optional server environment variable | A self-hosted operator may configure `SARVAM_API_KEY`; the entered session key takes precedence. |

**Trade-off:** BYOK introduces onboarding friction. A visitor without a key cannot perform fresh AI generation on an unconfigured deployment. A clearly labelled, pre-generated no-key gallery with editable examples and a video preview is a useful next improvement; it is not presented here as an implemented hosted feature.

**Trust boundary:** Streamlit is a server-side application. A masked field is not client-side-only credential storage: the hosting process receives the key and sends it to Sarvam in the `api-subscription-key` header. Use a dedicated key with appropriate limits where available, or run locally if you prefer to control the server. Never commit keys or put them into story inputs. Clearing the input does not revoke the underlying credential. This prototype is not a production credential vault or multi-tenant quota management system.

## Architecture

The central architectural decision is to separate **creative generation, language localization, speech synthesis and deterministic media rendering**. A reusable content blueprint connects these stages, so changing an output format does not require rebuilding the entire story.

```mermaid
flowchart TD
    U[Adaptive Streamlit workspace] --> S{Input type}
    S -->|Public HTTPS URL| E[Bounded source extraction]
    S -->|Written thoughts| C[Creator context]
    S -->|Voice note| STT[Saaras v4 speech to text]
    STT --> C
    E --> B[Numbered evidence and creative brief]
    C --> B
    B --> I{Intent selection}
    I -->|Auto-detect| P[Sarvam Prism]
    I -->|Explicit| G[Sarvam-105B content generation]
    P --> G
    G --> V[Structured output and reference checks]
    V --> D[Cached English content blueprint]
    D --> L[Mayura localization when needed]
    L --> T[Editable post / TXT]
    L --> K[Skia carousel renderer / PNG]
    D --> SD[Sarvam-105B video storyboard]
    SD --> SL[Mayura scene localization]
    SL --> TT[Bulbul v3 scene narration]
    TT --> A[WAV duration and timeline]
    SD --> ART[Procedural scene artwork]
    SL --> ART
    ART --> F[FFmpeg composition]
    A --> F
    F --> MP[ffprobe duration check / MP4]
```

### One blueprint, multiple expressions

The English draft is the canonical story. It holds the caption, three cards, creative settings and source evidence. The adaptive workspace reuses that draft for different output formats. The video director creates a compact scene plan from the existing draft and selected evidence instead of starting from an unrelated prompt.

For another language, Mayura localizes the required text. English bypasses translation. Successful translations and video stages are cached within the current session. Manual edits are kept separately from the canonical draft; they are not automatically translated or used to regenerate the video. A one-time explicit refinement updates the canonical story and invalidates dependent previews.

### Why a smaller structured output?

The content engine uses the original Classic storytelling prompts with additional intent and perspective guidance. For Storytelling, the narrative follows a scene, problem, turning point and ending. The caption and cards share a narrative rather than acting as independent summaries.

We deliberately avoid requiring a large serialized editorial analysis before producing usable copy. The content generation and video storyboard have separate output budgets (5,000 and 2,500 tokens respectively in the Classic Adaptive configuration). The model is asked for structured JSON with reasoning effort set to `none`; Pydantic and application-level checks reject incomplete or invalid results. These ceilings bound requests but do not guarantee that every generation will succeed.

## How we use Sarvam AI

Sarvam is the intelligence and speech layer of StoryRang, not an incidental API integration. Each product has a distinct role in the creative workflow.

| Sarvam product | Role in StoryRang | Why it matters |
| --- | --- | --- |
| **Sarvam-105B** | Generates the canonical English caption and three cards; separately directs the video storyboard. | Turns source material and creative settings into structured narratives and visual scene instructions. |
| **Sarvam Prism** | Resolves communication intent when the user chooses Auto-detect. | Separates deciding what kind of story to tell from writing the story. Explicit intent bypasses Prism. |
| **Saaras v4** | Transcribes optional voice notes using code-mixed speech recognition. | Allows creators to begin with spoken ideas rather than a polished written prompt. |
| **Mayura v1** | Localizes captions, card copy, scene titles and narration into the selected Indian language. | Reuses a shared story across languages and supports native-script output. |
| **Bulbul v3** | Synthesizes individual scene narrations in the selected language. | Supplies the spoken performance and actual audio durations that drive the video timeline. |

### Sarvam-105B: creative writer and video director

The first generation request combines numbered evidence with theme, audience, persona, platform and creative guidance. The second, only when video is requested, asks for a bounded storyboard of five to seven scenes. Each scene describes its narration, title, character, expression, gesture, background, prop, motion and evidence references. The LLM selects from supported visual vocabulary; it does not emit executable drawing code.

### Prism: a focused decision layer

The integration submits source context and a choice question about the creator's communication goal. The selected intent is mapped to writing guidance. Prism is not used to grade every output, nor is it a mandatory call when the user has already selected a goal. Availability depends on the account's product access and the API response matching the expected contract.

### Saaras: speak before you write

The voice input accepts a short PCM WAV recording (up to 30 seconds and 5 MB). Saaras is requested with `saaras:v4`, code-mix mode and the selected input language or automatic detection. The returned transcript is editable before story creation. This supports a natural starting point for creators who prefer speaking, including mixed-language input.

### Mayura: localization as a separate stage

Mayura receives the text fields that need translation, not the complete website or video. The translation request uses `mayura:v1`, native-script output and formal or modern-colloquial mode depending on theme. Text is split into bounded chunks and successful results are reused. English skips the translation request. Script checks are useful structural safeguards but do not establish fluency or factual accuracy.

## From text to a narrated video

**Bulbul is a text-to-speech model, not a video generation model.** The creative engineering challenge was to build a video system around its audio output, using speech as the timing reference and a custom visual renderer to create the accompanying scenes.

```mermaid
flowchart LR
    A[Existing story] --> B[5–7 scene storyboard]
    B --> C[Localize scene text]
    C --> D[Bulbul v3 per scene]
    D --> E[Decode and validate WAV]
    E --> F[Measure actual audio duration]
    F --> G[Audio-driven scene timeline]
    B --> H[Draw characters, props and backgrounds]
    C --> H
    H --> J[1080 × 1920 scene frames]
    J --> K[FFmpeg motion and encoding]
    G --> K
    E --> K
    K --> L[Concatenate and verify MP4]
```

### 1. Direct the story before synthesizing speech

The video director selects a compact set of evidence and the existing caption/card content. Sarvam-105B returns a structured storyboard with a small visual vocabulary: presenter, developer or robot; expressions such as happy, thinking or surprised; actions such as pointing or explaining; and backgrounds such as office, classroom, studio or abstract. This gives the model creative control while keeping the renderer predictable.

### 2. Localize and synthesize each scene

Mayura translates scene titles and narration when a non-English language is selected. The application checks narration character budgets before sending individual scene texts to Bulbul. The default configuration uses `bulbul:v3`, speaker `shubh`, a target language code and a configurable speaking pace.

Each scene is synthesized separately. This makes the audio reusable, provides a natural boundary for scene-level captions and allows completed scenes to be retained when a later request fails. The response audio is decoded from Base64 and checked as WAV data before use.

### 3. Let speech determine the visual timeline

Rather than guessing how long a sentence takes to speak, StoryRang measures the returned audio:

```text
speech_duration = WAV frame count / sample rate
scene_duration  = speech_duration + 0.25 seconds
```

The timeline targets 45 seconds. If the combined duration is shorter, the remaining time is distributed across the scenes as visual holds. Durations are rounded up to the video frame grid. If the initial timeline exceeds 49 seconds, the user is asked to adjust the speaking pace and resume; the application does not deliberately cut the narration to fit.

For example, a scene with 6.4 seconds of speech initially receives 6.65 seconds of screen time, before any distributed hold and frame rounding. This is an illustrative calculation, not a measured benchmark.

This approach matters for multilingual video: the same story can take different amounts of time to speak in Tamil, Hindi or English. Measuring actual audio is more reliable than assuming equal timing from English word counts alone.

### 4. Compose the visual performance

Skia draws a portrait frame for each scene using a consistent palette, a character pose, a contextual prop, a background and localized text. The scene narration is displayed as on-screen text; it is synchronized at scene level, not word-by-word karaoke timing or lip synchronization.

The creator can optionally discover and select up to three source images, subject to availability and permission. The application uses these as scene visuals when selected by the storyboard. Otherwise, it uses its own reusable illustrations. The source image is not passed to Bulbul, which receives text only.

### 5. Render and verify the MP4

FFmpeg applies gentle pan, zoom or static motion to each scene frame, combines it with the corresponding WAV audio, pads the audio for visual holds and encodes a video segment. Segments are concatenated into an MP4. `ffprobe` checks the final duration before the download is offered.

| Video configuration | Value |
| --- | --- |
| Aspect ratio | 9:16 portrait |
| Resolution | 1080 × 1920 |
| Frame rate | 30 FPS |
| Scene count | 5–7 |
| Target duration | 45 seconds |
| Accepted final duration | 40–50 seconds |
| Video / audio codecs | H.264 / AAC |
| Output | MP4, up to 80 MB |
| Rendering | Server-side Skia and FFmpeg; no external video generation API |

### 6. Reuse successful work

The video job retains its storyboard, localized scene text, downloaded visuals and successful audio clips in session memory. Audio cache identity includes the text, language, model, speaker and pace. Resuming a failed job can reuse completed stages; changing the pace requires new audio for that pace. Changing only the palette can reuse narration. Only the most recently rendered MP4 is retained, keyed by its settings, to limit session memory.

This is how a TTS API becomes the foundation of a complete short-video experience: **story direction → localized speech → measured timing → illustrated scenes → playable media**.

## The creative engineering behind our illustrations

We wanted StoryRang to have a recognizable visual identity without requiring another paid image-generation service. Instead of asking a model to generate pixels, we designed a small library of original, reusable illustrations using Skia drawing primitives.

The sketch is represented in code: circles, rounded rectangles, lines, curves and paths become recognizable objects. The model selects a scene or the application matches a topic; the renderer supplies the actual artwork.

### Example: turning a bus sketch into a reusable illustration

```text
       rounded rectangle = bus body
       ┌─────────────────────┐
       │  ┌──┐ ┌──┐ ┌──┐    │  ← window rectangles
       │  └──┘ └──┘ └──┘    │
       │ ─────────────────── │  ← accent stripe
       └───◉────────────◉─────┘  ← wheel circles
```

The actual bus illustration in `illustrations.py` uses a rounded rectangle, three window boxes, a colored line and concentric wheel circles. Other illustrations use the same vocabulary of shapes, including curved paths for expressive features. This is a schematic of the drawing technique, not a screenshot of the rendered artwork.

```python
# Adapted from the Bus branch in illustrations.py
self.box(-85, -57, 170, 103, 20, GOLD)
for offset in (-70, -24, 22):
    self.box(offset, -42, 37, 37, 6, CREAM, 5)
self.line((-83, 12), (82, 12), color=self.accent, width=10)
for offset in (-52, 52):
    self.dot(offset, 47, 18, self.ink)
    self.dot(offset, 47, 8, CREAM)
```

There are 15 topic illustrations: Bus, Coffee, Camera, Privacy, Code, Message, AI, Money, Learning, Nature, Health, Travel, Idea, Search and Success.

The same drawing library is reused in video. A character is assembled from shapes for the head, eyes, mouth and body. Different expressions and gestures are drawn using alternate paths and line positions. A pointing character, for example, uses a different arm path from a celebrating character. These are programmatically posed illustrations with camera motion, not fully animated or lip-synced characters.

### How the three-card carousel is built

1. Sarvam-105B generates three connected cards with titles, short body copy and evidence references.
2. Keyword matching against the English card text suggests a topic illustration for each card. The title receives extra weight. Search, Idea and Success are fallback topics.
3. The creator can override the suggested picture, choose Cartoon or Infographic and select Marigold, Lagoon or Lilac.
4. Skia composes each 1080 × 1080 canvas using the selected palette, illustration, localized text, card number and footer. Cartoon mode pairs a recurring character with a topic picture; Infographic mode shows all three topics and highlights the active card.
5. Skia's paragraph layout and ICU support text shaping and wrapping with installed fonts. The renderer adjusts font sizes to fit the available text region.
6. For public sources, a printed source link and, when encodable, a locally generated QR code are included. Personal stories have no public source link.
7. The user can edit card copy and download each PNG without another AI generation call.

```text
  ┌────────────────────────────┐
  │ StoryRang           01/03  │  Branding and sequence
  │ ┌────────────────────────┐ │
  │ │ Character + topic icon │ │  Reusable vector artwork
  │ └────────────────────────┘ │
  │ Localized title            │  Script-aware text layout
  │ Short localized body       │
  │ ────────────────────────── │
  │ Source link          [QR]  │  Attribution when available
  └────────────────────────────┘
             1080 × 1080
```

This is a schematic layout, not an exported card. The approach keeps artwork consistent across languages, makes visual changes inexpensive and avoids an external image generation dependency. The trade-off is a deliberately bounded illustration vocabulary rather than unlimited photorealistic imagery.

## Engineering decisions and trade-offs

| Decision | Benefit | Trade-off |
| --- | --- | --- |
| Canonical English blueprint | Reuse the same narrative across formats and languages. | Translation may lose nuance; creator review remains important. |
| Structured LLM outputs | Predictable card and scene contracts for deterministic rendering. | Model responses can violate schemas or exceed token ceilings. |
| Explicit intent or Prism Auto | Avoid unnecessary classification calls when the goal is known. | Auto mode depends on Prism availability. |
| Per-scene TTS | Measure timing and resume partially completed narration. | Several API requests may be needed for one video. |
| Audio-driven timing | Adapt visuals to the actual spoken language. | Long narration may require manual pace adjustment. |
| Procedural illustration | Consistent visual identity, local rendering and no image-generation charges. | Limited set of objects, poses and styles. |
| Session caching | Reuse successful generation, localization and audio stages. | Not persistent storage; a new session may require fresh generation. |
| Adaptive Streamlit workspace | One creator experience from input to output. | Rendering consumes hosting CPU and memory; no background job queue. |
| BYOK | Avoid exposing shared credentials or exhausting developer credits. | Visitors need their own key for live generation. |

## Under the hood

| Module | Responsibility |
| --- | --- |
| [`app.py`](app.py), [`studio/`](studio/) | Adaptive workspace, session key, creative settings, previews, editing and downloads. |
| [`sources.py`](sources.py) | Bounded public-source fetching and numbered excerpts. |
| [`editorial/context.py`](editorial/context.py), [`editorial/frameworks.py`](editorial/frameworks.py) | Creator context, communication intent and perspective guidance. |
| [`editorial/intent.py`](editorial/intent.py), [`integrations/prism.py`](integrations/prism.py) | Optional Prism intent classification. |
| [`integrations/saaras.py`](integrations/saaras.py) | WAV validation and voice transcription. |
| [`story.py`](story.py) | Sarvam-105B creative generation, structured output and validation. |
| [`editorial/blueprint.py`](editorial/blueprint.py), [`translation.py`](translation.py) | Canonical content, Mayura localization, session reuse and refinement. |
| [`illustrations.py`](illustrations.py), [`render.py`](render.py) | Original drawing primitives, topic selection, multilingual PNG composition and QR codes. |
| [`video/director.py`](video/director.py), [`video/models.py`](video/models.py) | Structured storyboard and scene validation. |
| [`video/speech.py`](video/speech.py) | Bulbul requests, WAV validation, duration measurement and audio caching. |
| [`video/source_assets.py`](video/source_assets.py), [`video/composer.py`](video/composer.py) | Optional source visuals and procedural portrait scene composition. |
| [`video/pipeline.py`](video/pipeline.py), [`video/renderer.py`](video/renderer.py) | Stage reuse, audio-driven timeline, FFmpeg encoding and final duration checks. |
| [`video/studio.py`](video/studio.py), [`video/config.py`](video/config.py) | Video controls, preview, configuration and resource bounds. |

## Run locally

Python 3.12 is recommended. Install FFmpeg (including `ffprobe`) and fonts covering the languages you want to render. On macOS, FFmpeg can be installed with `brew install ffmpeg`. On Debian/Ubuntu, the repository's `packages.txt` lists the Linux system dependencies, including graphics libraries and Noto fonts. Streamlit Community Cloud uses that file for system packages.

```sh
git clone https://github.com/SowmyaLR/SarvamHAckathon.git
cd SarvamHAckathon
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501) and supply your Sarvam key in the sidebar. A local operator can optionally set `SARVAM_API_KEY` in the environment instead. Never commit credentials.

## Responsible use and current limitations

- Public URL fetching accepts HTTPS on port 443, checks public IPv4 addresses at redirects, pins the connection IP with TLS hostname verification and limits response sizes. It does not execute JavaScript, clone repositories, parse PDFs or bypass paywalls. These controls reduce risk but are not a comprehensive security guarantee.
- Source extraction selects up to 18 excerpts of up to 850 characters each. Long documents can lose context. External content is untrusted, and valid reference IDs do not prove that a claim is supported.
- Story inputs, selected excerpts and necessary text/audio are sent to the corresponding Sarvam services. Submit only content you have permission to share; do not submit confidential or sensitive material without appropriate authorization.
- Manual editing and visual rendering do not require new AI calls. Fresh generation, uncached localization, transcription, refinement and speech synthesis may consume credits. There is no guarantee of zero-cost retries or successful completion within the configured limits.
- Review names, claims, regional-language fluency and source attribution before publishing. Script validation is not a fluency or factuality evaluation. Creator thoughts can be supplied as context, but precise adherence to a requested narrative angle is not guaranteed.
- The video is illustrated, scene-based motion graphics with scene-level captions. It is not photorealistic text-to-video, word-level subtitle alignment or lip-synced animation. Optional source images require permission to reuse.
- The hosted prototype does not provide production authentication, application-level rate limiting or persistent project storage. Save downloads before starting a new story or ending the session. API availability, quotas, translation length, font coverage and hosting resources can affect generation.

## Roadmap

- **No-key sample gallery:** pre-generated editable posts, illustrated cards and narrated MP4 previews for first-time visitors and judges.
- **Stronger creator-direction adherence:** make the supplied message more consistently influence the post, carousel and video narrative, with quality evaluation across languages.
- **Narration reliability:** improve multilingual duration estimation and structured storyboard compliance without unnecessary paid retries.
- **More creative visuals:** expand illustration templates, poses, transitions and accessibility options.
- **Document AI:** explore scanned papers and PDF inputs in a future version.

## Built with

[Sarvam AI documentation](https://docs.sarvam.ai/) · [Streamlit](https://streamlit.io/) · [Skia](https://skia.org/) · [FFmpeg](https://ffmpeg.org/) · [Pydantic](https://docs.pydantic.dev/) · Python · HTTPX · QRCode

<div align="center">

**Your ideas deserve to be heard in every language.**

**அடுத்த கதை எந்த லிங்க்ல இருந்து?** 👀

[Try StoryRang](https://storyrang.streamlit.app/)

</div>
