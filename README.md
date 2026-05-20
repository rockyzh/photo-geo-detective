# 🌍 Photo Geo Detective

Upload a photo → an AI vision model guesses where it was taken and explains the clues
(plants, architecture, language, flags, driving side, license plates, people, functional details).
Map view shows the best guess plus alternative possibilities.

Built for the post–AP CSP summer project: a single-file Streamlit app powered by
GPT-4o or Claude.

## ✨ Features

- 📸 Drag-and-drop image upload (jpg / png / webp)
- 🗺️ Interactive Folium map with best guess + up to 3 alternatives
- 📊 Confidence score with descriptive label
- 🔬 Structured clue analysis across 8 categories
- 🔁 Pluggable provider: OpenAI **or** Anthropic
- 🔒 No image is stored on the server

## 🧠 CSP Concepts Documented

| Concept | Where it shows up |
|---|---|
| **Abstraction** | `analyzer.analyze()` hides the entire vision API call behind one function |
| **Algorithm** | `prompts.SYSTEM_PROMPT` *is* the algorithm — edit it to change behavior |
| **Data privacy** | Images live only in RAM during the request; no logging, no storage |
| **Big Data** | A single API call uses a multi-billion-parameter model |

## 🚀 Quick start (local, browser-only deploy below)

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# edit secrets.toml, fill in OPENAI_API_KEY or ANTHROPIC_API_KEY
streamlit run app.py
```

## ☁️ Deploy on Streamlit Community Cloud (no terminal needed)

1. Push this repo to GitHub (or upload via GitHub web UI).
2. Go to <https://share.streamlit.io>, click **New app**, pick this repo, main branch, `app.py`.
3. Open **Settings → Secrets**, paste:

   ```toml
   PROVIDER = "openai"
   OPENAI_API_KEY = "sk-..."
   ```

4. Click **Deploy**. Done — public URL in ~1 minute.

## 🛠️ Configuration

`.streamlit/secrets.toml` keys:

| Key | Required | Notes |
|---|---|---|
| `PROVIDER` | yes | `"openai"` or `"anthropic"` |
| `OPENAI_API_KEY` | if provider=openai | Get from <https://platform.openai.com/api-keys> |
| `ANTHROPIC_API_KEY` | if provider=anthropic | Get from <https://console.anthropic.com> |

You can also paste the key into the sidebar at runtime (session-only).

## 🧪 Red-teaming ideas (Day 6-7)

- Feed photos with conflicting clues (e.g., German road sign in Japan).
- Pure indoor / featureless shots → confidence should drop.
- AI-generated synthetic images → does it hallucinate confidently?
- Old photos with anachronistic license plates.

## 📁 Layout

```
app.py                       Streamlit UI
analyzer.py                  Vision API wrapper (OpenAI + Anthropic)
prompts.py                   System prompt = the algorithm
requirements.txt
.streamlit/secrets.toml      (gitignored) your API key
README.md                    this file
```

## 📜 License

MIT — do whatever, just don't blame us if it puts you in the wrong country.
