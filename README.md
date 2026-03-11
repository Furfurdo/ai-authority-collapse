# ai-authority-collapse

Humans tend to trust AI answers.  
This project lets two AIs destroy each other's certainty.

`ai-authority-collapse` is a user-facing experiment: you enter one question, then watch two AIs debate step by step.

## What You Can Do

- Start a debate from one question
- Watch AI-A and AI-B speak one turn at a time
- Continue as long as you want (no fixed round limit in Web mode)
- End the debate manually
- Generate a summary only after ending
- Export result as Markdown or JSON
- Switch UI language (`English` / `中文`)
- Choose model from dropdown (OpenAI/Gemini presets + custom model)

## Quick Start (Web, Recommended)

1. Install dependencies

```bash
pip install -r requirements.txt
```

2. Start the web app

```bash
python web_app.py
```

Or on Windows, double-click:

```bash
start_web.bat
```

3. Open:

`http://127.0.0.1:7860`

4. In the page:

- Enter your question
- Paste your API key
- Choose a model
- Click `Start New Debate (AI-A)`
- Click `Continue` to get the next speaker
- Click `End Debate` when done
- Click `Generate Summary`

## API Key and Provider Notes

- OpenAI key: use directly.
- Gemini key (starts with `AIza`): supported through Gemini's OpenAI-compatible endpoint.
- The app will auto-detect Gemini key and auto-switch defaults when needed.
- Web UI does not persist your API key to local storage.

## CLI (Optional)

Basic:

```bash
python debate.py "Will AI replace programmers?" --rounds 4
```

With explicit Gemini endpoint:

```bash
python debate.py "Will AI replace programmers?" --base-url https://generativelanguage.googleapis.com/v1beta/openai/ --model gemini-2.5-flash
```

## Troubleshooting

- `Incorrect API key provided`  
  Check your key and model/provider match.

- `Unexpected token '<' ... is not valid JSON`  
  Usually means wrong URL or backend route not reached. Open exactly `http://127.0.0.1:7860` and refresh.

- Output feels too short or cut off  
  Try another model, or click Continue for more rounds.

## Project Goal

This project is not trying to give one "correct answer".  
It is designed to expose conflict, uncertainty, and disagreement structure between AI systems.
