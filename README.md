# 🌍 Photo Geo Detective

Upload a photo → an AI vision model guesses where it was taken and explains the clues
(plants, architecture, language, flags, driving side, license plates, people, functional details).
Map view shows the best guess plus alternative possibilities.

Built for the post–AP CSP summer project: a single-file Streamlit app powered by
Azure OpenAI GPT-4o (default), OpenAI, or Claude.

## ✨ Features

- 📸 Drag-and-drop image upload (jpg / png / webp)
- 🗺️ Interactive Folium map with best guess + up to 3 alternatives
- 📊 Confidence score with descriptive label
- 🔬 Structured clue analysis across 8 categories
- 🔁 Pluggable provider: **Azure OpenAI** (default) · OpenAI · Anthropic
- 🔒 No image is stored on the server

## 🧠 CSP Concepts Documented

| Concept | Where it shows up |
|---|---|
| **Abstraction** | `analyzer.analyze()` hides the entire vision API call behind one function |
| **Algorithm** | `prompts.SYSTEM_PROMPT` *is* the algorithm — edit it to change behavior |
| **Data privacy** | Images live only in RAM during the request; no logging, no storage |
| **Big Data** | A single API call uses a multi-billion-parameter model |

## 🖥️ Run locally

**Requirements:** Python 3.10+ (macOS system Python 3.9 will NOT work — install from <https://python.org> or `brew install python@3.12`).

```bash
# 1. Clone
git clone https://github.com/rockyzh/photo-geo-detective.git
cd photo-geo-detective

# 2. Virtual env + dependencies
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -U pip
pip install -r requirements.txt

# 3. Configure secrets
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Open .streamlit/secrets.toml and fill in the Azure OpenAI values

# 4. Run
streamlit run app.py
```

Browser opens at <http://localhost:8501>. Upload an image → **Analyze location**.

> Don't want to edit the file? Just `streamlit run app.py` and paste your endpoint /
> key / deployment in the sidebar at runtime (session-only, cleared on refresh).

### Common gotchas

- **`pip install` hangs on `streamlit-folium`** → `pip install -U pip` first.
- **macOS: `command not found: python3`** → `brew install python@3.12`.
- **Azure error `DeploymentNotFound`** → `AZURE_OPENAI_DEPLOYMENT` must be the *deployment name* you set in Azure AI Foundry, not the model id.
- **Azure error `model does not support vision`** → the deployed model must be vision-capable (`gpt-4o`, `gpt-4o-mini`, or `gpt-4-turbo` with vision). Plain `gpt-4` won't work.

## ☁️ Deploy on Streamlit Community Cloud (no terminal needed)

1. Push this repo to GitHub (or upload via GitHub web UI).
2. Go to <https://share.streamlit.io>, click **New app**, pick this repo, main branch, `app.py`.
3. Open **Settings → Secrets**, paste:

   ```toml
   PROVIDER = "azure"
   AZURE_OPENAI_ENDPOINT   = "https://YOUR-RESOURCE.openai.azure.com"
   AZURE_OPENAI_API_KEY    = "YOUR_KEY"
   AZURE_OPENAI_DEPLOYMENT = "gpt-4o"
   AZURE_OPENAI_API_VERSION = "2024-10-21"
   ```

4. Click **Deploy**. Done — public URL in ~1 minute.

## 🛠️ Configuration

`.streamlit/secrets.toml` keys:

| Key | Required | Notes |
|---|---|---|
| `PROVIDER` | yes | `"azure"` · `"openai"` · `"anthropic"` |
| `AZURE_OPENAI_ENDPOINT` | if provider=azure | e.g. `https://my-resource.openai.azure.com` |
| `AZURE_OPENAI_API_KEY` | if provider=azure | From the resource's Keys & Endpoint blade |
| `AZURE_OPENAI_DEPLOYMENT` | if provider=azure | Deployment name you created in AI Foundry |
| `AZURE_OPENAI_API_VERSION` | optional | Default `2024-10-21` |
| `OPENAI_API_KEY` | if provider=openai | <https://platform.openai.com/api-keys> |
| `ANTHROPIC_API_KEY` | if provider=anthropic | <https://console.anthropic.com> |

### Azure setup checklist

1. Create an **Azure OpenAI** resource (or Azure AI Foundry project).
2. In **AI Foundry → Deployments**, deploy `gpt-4o` — the *deployment name* is what you put in `AZURE_OPENAI_DEPLOYMENT`.
3. Copy **Endpoint** + **Key 1** from the resource's **Keys and Endpoint** blade.
4. Make sure the model supports **vision** (`gpt-4o`, `gpt-4o-mini`, `gpt-4-turbo` with vision).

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
