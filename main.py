from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from openai import OpenAI

from debate_engine import DebateEngine


TEXTS = {
    "en": {
        "question": "Question",
        "stances": "Generated stances",
        "summary": "Debate Summary",
        "memory_mode": "Memory mode",
        "missing_key": "Missing OPENAI_API_KEY environment variable.",
        "ask_question": "Enter a question (type 'exit' to quit): ",
        "bye": "Session ended.",
        "saved": "Saved:",
    },
    "zh": {
        "question": "\u95ee\u9898",
        "stances": "\u81ea\u52a8\u751f\u6210\u7acb\u573a",
        "summary": "\u8fa9\u8bba\u603b\u7ed3",
        "memory_mode": "\u8bb0\u5fc6\u6a21\u5f0f",
        "missing_key": "\u672a\u68c0\u6d4b\u5230 OPENAI_API_KEY \u73af\u5883\u53d8\u91cf\u3002",
        "ask_question": "\u8bf7\u8f93\u5165\u95ee\u9898\uff08\u8f93\u5165 exit \u9000\u51fa\uff09\uff1a",
        "bye": "\u4f1a\u8bdd\u5df2\u7ed3\u675f\u3002",
        "saved": "\u5df2\u4fdd\u5b58\uff1a",
    },
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="An AI-vs-AI debate experiment where authority collapses through conflict."
    )
    parser.add_argument("question", nargs="?", help="Question for the two AIs to debate.")
    parser.add_argument(
        "--rounds",
        type=int,
        default=4,
        help="Number of debate rounds (default: 4).",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        help="OpenAI model name (default: OPENAI_MODEL or gpt-4o-mini).",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("OPENAI_BASE_URL", ""),
        help="Custom OpenAI-compatible base URL (for example Gemini OpenAI endpoint).",
    )
    parser.add_argument(
        "--lang",
        choices=["en", "zh"],
        default=os.getenv("DEBATE_LANG", "en"),
        help="Output and prompt language (en or zh).",
    )
    parser.add_argument(
        "--memory-mode",
        choices=["single", "dual"],
        default=os.getenv("DEBATE_MEMORY_MODE", "dual"),
        help="Context strategy: single(shared transcript) or dual(independent memories).",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Optional model temperature (0.0 to 2.0).",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Interactive mode for running multiple questions in one session.",
    )
    parser.add_argument(
        "--no-summary",
        action="store_true",
        help="Skip final summary generation for faster runs.",
    )
    parser.add_argument(
        "--save-md",
        default="",
        help="Save rendered debate to this markdown path.",
    )
    parser.add_argument(
        "--save-json",
        default="",
        help="Save structured debate result to this JSON path.",
    )
    parser.add_argument(
        "--output-dir",
        default="",
        help="Auto-save each run as markdown + json into this directory.",
    )
    return parser


def render_output(result: Dict[str, Any], lang: str) -> None:
    text = TEXTS[lang]
    print(f"{text['question']}: {result['question']}\n")
    print(f"{text['memory_mode']}: {result.get('memory_mode', 'dual')}")
    print(f"{text['stances']}:")
    print(f"AI-A: {result['stance_a']}")
    print(f"AI-B: {result['stance_b']}\n")

    for turn in result["turns"]:
        print(f"Round {turn.round_index}")
        print(f"AI-A: {turn.ai_a}\n")
        print(f"AI-B: {turn.ai_b}\n")

    if result.get("summary"):
        print(text["summary"])
        print(result["summary"])


def slugify(text: str) -> str:
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", text, flags=re.UNICODE)
    slug = slug.strip("-_")[:50]
    return slug or "debate"


def result_to_dict(result: Dict[str, Any]) -> Dict[str, Any]:
    turns = [
        {"round_index": turn.round_index, "ai_a": turn.ai_a, "ai_b": turn.ai_b}
        for turn in result["turns"]
    ]
    return {
        "question": result["question"],
        "stance_a": result["stance_a"],
        "stance_b": result["stance_b"],
        "memory_mode": result.get("memory_mode", "dual"),
        "turns": turns,
        "transcript_lines": result.get("transcript_lines", []),
        "summary": result.get("summary", ""),
    }


def result_to_markdown(result: Dict[str, Any], lang: str) -> str:
    text = TEXTS[lang]
    lines: List[str] = []
    lines.append(f"# {text['question']}: {result['question']}")
    lines.append("")
    lines.append(f"- {text['memory_mode']}: `{result.get('memory_mode', 'dual')}`")
    lines.append("")
    lines.append(f"## {text['stances']}")
    lines.append(f"- AI-A: {result['stance_a']}")
    lines.append(f"- AI-B: {result['stance_b']}")
    lines.append("")
    for turn in result["turns"]:
        lines.append(f"## Round {turn.round_index}")
        lines.append(f"**AI-A**: {turn.ai_a}")
        lines.append("")
        lines.append(f"**AI-B**: {turn.ai_b}")
        lines.append("")
    if result.get("summary"):
        lines.append(f"## {text['summary']}")
        lines.append(result["summary"])
        lines.append("")
    return "\n".join(lines)


def build_output_paths(question: str, output_dir: str) -> tuple[Path, Path]:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base_name = f"{stamp}-{slugify(question)}"
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    md_path = directory / f"{base_name}.md"
    json_path = directory / f"{base_name}.json"
    index = 1
    while md_path.exists() or json_path.exists():
        md_path = directory / f"{base_name}-{index}.md"
        json_path = directory / f"{base_name}-{index}.json"
        index += 1
    return md_path, json_path


def save_results(result: Dict[str, Any], args: argparse.Namespace) -> List[Path]:
    saved: List[Path] = []
    if args.save_md:
        md_path = Path(args.save_md)
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text(result_to_markdown(result, args.lang), encoding="utf-8")
        saved.append(md_path)
    if args.save_json:
        json_path = Path(args.save_json)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(result_to_dict(result), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        saved.append(json_path)
    if args.output_dir:
        md_path, json_path = build_output_paths(result["question"], args.output_dir)
        md_path.write_text(result_to_markdown(result, args.lang), encoding="utf-8")
        json_path.write_text(
            json.dumps(result_to_dict(result), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        saved.extend([md_path, json_path])
    return saved


def run_single_question(
    question: str,
    args: argparse.Namespace,
    client: OpenAI,
) -> int:
    engine = DebateEngine(
        client=client,
        model=args.model,
        rounds=args.rounds,
        lang=args.lang,
        temperature=args.temperature,
        memory_mode=args.memory_mode,
    )
    try:
        result = engine.run(
            question,
            include_summary=not args.no_summary,
            status_handler=lambda message: print(f"[+] {message}"),
        )
    except Exception as exc:  # noqa: BLE001
        print(f"Request failed: {exc}")
        print("Tip: verify API key, base URL, and model name match the provider.")
        return 1
    render_output(result, args.lang)
    saved = save_results(result, args)
    if saved:
        print()
        print(f"{TEXTS[args.lang]['saved']}")
        for path in saved:
            print(str(path))
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.rounds < 1:
        parser.error("--rounds must be >= 1")
    if args.temperature is not None and not (0.0 <= args.temperature <= 2.0):
        parser.error("--temperature must be between 0.0 and 2.0")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print(TEXTS[args.lang]["missing_key"])
        return 1

    using_gemini_key = api_key.startswith("AIza")
    base_url = args.base_url
    model = args.model

    if using_gemini_key and not base_url:
        base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
        print(f"[+] Auto-detected Gemini key, using base URL: {base_url}")
    if using_gemini_key and model.startswith("gpt-"):
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        print(f"[+] Auto-switched model to: {model}")

    client_kwargs: Dict[str, Any] = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    client = OpenAI(**client_kwargs)
    args.model = model

    if args.interactive or not args.question:
        while True:
            question = input(TEXTS[args.lang]["ask_question"]).strip()
            if question.lower() in {"exit", "quit", "q"}:
                print(TEXTS[args.lang]["bye"])
                return 0
            if not question:
                continue
            run_single_question(question, args, client)
            print()

    return run_single_question(args.question, args, client)


if __name__ == "__main__":
    raise SystemExit(main())
