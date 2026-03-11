# ai-authority-collapse

Humans tend to trust AI answers.  
This project lets two AIs destroy each other's certainty.

An experiment where two AIs challenge each other's authority through multi-round debate.

## MVP Scope

- CLI + Web UI
- One user question input
- Auto-generated opposing stances
- Multi-round AI vs AI rebuttal
- Final summary focused on disagreement structure, not winner picking

## UX + Function Upgrades

- Interactive mode (`--interactive`) for multiple questions in one session
- Bilingual debate (`--lang en|zh`)
- Switchable memory strategy (`--memory-mode single|dual`)
- Progress messages while generating stances, rounds, and summary
- Auto-retry for OpenAI calls to reduce transient failure interruptions
- Optional exports:
  - `--save-md path/to/file.md`
  - `--save-json path/to/file.json`
  - `--output-dir outputs/` (auto-save both formats each run)
- Optional `--no-summary` for faster iteration
- Optional `--temperature` for style variance

## Quick Start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set your API key:

```bash
set OPENAI_API_KEY=your_api_key_here
```

If you use a Gemini key (starts with `AIza`), the CLI will auto-switch to Gemini OpenAI-compatible endpoint and default model.

3. Run Web UI (recommended):

```bash
python web_app.py
```

Then open `http://127.0.0.1:7860`.

On Windows, you can also double-click:

```bash
start_web.bat
```

Web interaction mode:

- Switch `UI Language` between English and Chinese
- Choose model from dropdown (OpenAI/Gemini presets, or `Custom...`)
- Click `Start New Debate (AI-A)` to generate the first message
- Click `Continue` to generate one speaker at a time (`AI-A`, then `AI-B`, repeat)
- Debate has no fixed round limit in web mode; continue as long as you want
- Click `End Debate` when you want to stop
- Click `Generate Summary` only after ending
- For stability in long sessions, generation uses a recent-context window (display still keeps full transcript)

4. Run CLI:

```bash
python debate.py "Will AI replace programmers?" --rounds 4
```

Gemini explicit example:

```bash
set OPENAI_API_KEY=your_gemini_key
python debate.py "Will AI replace programmers?" --base-url https://generativelanguage.googleapis.com/v1beta/openai/ --model gemini-2.5-flash
```

Optional:

```bash
python debate.py "Will AI destroy humanity?" --model gpt-4o-mini --rounds 6
```

Dual-memory mode (recommended for stronger "two independent AIs" effect):

```bash
python debate.py "Will AI replace programmers?" --memory-mode dual --rounds 4
```

Single shared-memory baseline:

```bash
python debate.py "Will AI replace programmers?" --memory-mode single --rounds 4
```

Interactive:

```bash
python debate.py --interactive --lang zh --rounds 4 --output-dir outputs
```

Save files:

```bash
python debate.py "Will AI replace programmers?" --lang zh --save-md out/debate.md --save-json out/debate.json
```

## Project Structure

- `app/application/session_service.py`: session use-case orchestration
- `app/domain/session.py`: debate session state machine and rules
- `app/domain/errors.py`: domain-level error types
- `app/infra/repo/base.py`: session repository abstraction
- `app/infra/repo/memory_repo.py`: in-memory repository implementation
- `main.py`: CLI argument parsing and output rendering
- `web_app.py`: Flask API + local web server
- `web/index.html`: web UI
- `web/app.js`: frontend interactions and result rendering
- `web/styles.css`: web visual design
- `start_web.bat`: one-click Windows launcher
- `debate_engine.py`: orchestration of stance generation, debate rounds, summary
- `stance_generator.py`: creates two opposing stances from one question
- `response_generator.py`: generates each side's rebuttal per round
- `summary_generator.py`: produces final controversy-centered summary
- `openai_utils.py`: OpenAI call wrapper with retry handling
- `debate.py`: simple entrypoint

## Notes

- Default model is `gpt-4o-mini`; override with `--model`.
- `--base-url` supports OpenAI-compatible providers.
- Default memory mode is `dual`.
- `dual` uses two separate internal memories with cross-fed messages.
- `single` uses one shared transcript for both sides.
- Debate quality depends on the model and prompt.
- The goal is tension and logical escalation, not correctness guarantees.

