from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from flask import Flask, jsonify, request, send_from_directory
from openai import OpenAI
from werkzeug.exceptions import HTTPException

from app.application.session_service import SessionService, result_to_markdown
from app.domain.errors import InvalidSessionTransitionError, SessionNotFoundError
from app.infra.repo.memory_repo import InMemorySessionRepository
from debate_engine import DebateEngine

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


def resolve_provider(api_key: str, base_url: str, model: str) -> Dict[str, Any]:
    notices: List[str] = []
    using_gemini_key = api_key.startswith("AIza")

    if using_gemini_key and not base_url:
        base_url = GEMINI_BASE_URL
        notices.append(f"Auto-detected Gemini key, base_url set to {base_url}")

    if using_gemini_key and model.startswith("gpt-"):
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        notices.append(f"Auto-switched model to {model}")

    return {"base_url": base_url, "model": model, "notices": notices}


def parse_common_payload(payload: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[Tuple[Any, int]]]:
    question = str(payload.get("question", "")).strip()
    if not question:
        return None, (jsonify({"ok": False, "error": "question is required"}), 400)

    lang = str(payload.get("lang", "zh")).strip().lower()
    if lang not in {"zh", "en"}:
        return None, (jsonify({"ok": False, "error": "lang must be zh or en"}), 400)

    memory_mode = str(payload.get("memory_mode", "dual")).strip().lower()
    if memory_mode not in {"single", "dual"}:
        return None, (jsonify({"ok": False, "error": "memory_mode must be single or dual"}), 400)

    model = str(payload.get("model", os.getenv("OPENAI_MODEL", "gpt-4o-mini"))).strip()
    base_url = str(payload.get("base_url", os.getenv("OPENAI_BASE_URL", ""))).strip()

    temperature_value = payload.get("temperature")
    temperature: float | None
    if temperature_value in (None, "", "null"):
        temperature = None
    else:
        try:
            temperature = float(temperature_value)
        except (TypeError, ValueError):
            return None, (jsonify({"ok": False, "error": "temperature must be a number"}), 400)
        if not 0.0 <= temperature <= 2.0:
            return None, (jsonify({"ok": False, "error": "temperature must be between 0.0 and 2.0"}), 400)

    api_key = str(payload.get("api_key", "")).strip() or os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return None, (jsonify({"ok": False, "error": "api_key is required"}), 400)

    resolved = resolve_provider(api_key=api_key, base_url=base_url, model=model)
    return {
        "question": question,
        "lang": lang,
        "memory_mode": memory_mode,
        "model": resolved["model"],
        "base_url": resolved["base_url"],
        "temperature": temperature,
        "api_key": api_key,
        "resolved": resolved,
    }, None


def parse_rounds(payload: Dict[str, Any]) -> Tuple[Optional[int], Optional[Tuple[Any, int]]]:
    try:
        rounds = int(payload.get("rounds", 4))
    except (TypeError, ValueError):
        return None, (jsonify({"ok": False, "error": "rounds must be an integer"}), 400)
    if rounds < 1 or rounds > 12:
        return None, (jsonify({"ok": False, "error": "rounds must be in [1, 12]"}), 400)
    return rounds, None


def _engine_result_to_dict(result: Dict[str, Any]) -> Dict[str, Any]:
    turns = [
        {"round_index": turn.round_index, "ai_a": turn.ai_a, "ai_b": turn.ai_b}
        for turn in result["turns"]
    ]
    message_count = 0
    for turn in turns:
        if turn["ai_a"].strip():
            message_count += 1
        if turn["ai_b"].strip():
            message_count += 1
    return {
        "question": result["question"],
        "stance_a": result["stance_a"],
        "stance_b": result["stance_b"],
        "memory_mode": result.get("memory_mode", "dual"),
        "turns": turns,
        "transcript_lines": result.get("transcript_lines", []),
        "summary": result.get("summary", ""),
        "done": True,
        "ended": True,
        "next_speaker": "AI-A",
        "total_rounds": len(turns),
        "message_count": message_count,
    }


def _create_client(api_key: str, base_url: str) -> OpenAI:
    kwargs: Dict[str, Any] = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAI(**kwargs)


def create_app() -> Flask:
    static_dir = Path(__file__).parent / "web"
    app = Flask(__name__, static_folder=str(static_dir), static_url_path="/static")

    repository = InMemorySessionRepository()
    session_service = SessionService(repository=repository)

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException) -> Any:
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": f"{err.code} {err.name}: {err.description}"}), err.code
        return err

    @app.errorhandler(Exception)
    def handle_unexpected_exception(err: Exception) -> Any:
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": f"Internal server error: {err}"}), 500
        return (
            "<h1>Internal Server Error</h1><p>Check server logs for details.</p>",
            500,
            {"Content-Type": "text/html; charset=utf-8"},
        )

    @app.get("/")
    def index() -> Any:
        return send_from_directory(static_dir, "index.html")

    @app.get("/api/health")
    def health() -> Any:
        return jsonify({"ok": True})

    @app.post("/api/debate")
    def generate_debate_once() -> Any:
        payload = request.get_json(silent=True) or {}
        common, error = parse_common_payload(payload)
        if error:
            return error
        assert common is not None

        rounds, rounds_error = parse_rounds(payload)
        if rounds_error:
            return rounds_error
        assert rounds is not None

        status: List[str] = []
        try:
            client = _create_client(api_key=common["api_key"], base_url=common["base_url"])
            engine = DebateEngine(
                client=client,
                model=common["model"],
                rounds=rounds,
                lang=common["lang"],
                temperature=common["temperature"],
                memory_mode=common["memory_mode"],
            )
            result = engine.run(common["question"], include_summary=True, status_handler=lambda msg: status.append(msg))
            result_dict = _engine_result_to_dict(result)
            markdown = result_to_markdown(result_dict, lang=common["lang"])
            return jsonify(
                {
                    "ok": True,
                    "result": result_dict,
                    "latest_event": None,
                    "markdown": markdown,
                    "status": status,
                    "resolved": common["resolved"],
                }
            )
        except Exception as exc:  # noqa: BLE001
            return jsonify({"ok": False, "error": str(exc), "status": status, "resolved": common["resolved"]}), 500

    @app.post("/api/session/start")
    def start_session() -> Any:
        payload = request.get_json(silent=True) or {}
        common, error = parse_common_payload(payload)
        if error:
            return error
        assert common is not None
        try:
            data = session_service.start_session(common)
            return jsonify({"ok": True, **data})
        except Exception as exc:  # noqa: BLE001
            return jsonify({"ok": False, "error": str(exc), "status": [], "resolved": common["resolved"]}), 500

    @app.post("/api/session/step")
    def step_session() -> Any:
        payload = request.get_json(silent=True) or {}
        session_id = str(payload.get("session_id", "")).strip()
        if not session_id:
            return jsonify({"ok": False, "error": "session_id is required"}), 400
        try:
            data = session_service.step_session(session_id)
            return jsonify({"ok": True, **data})
        except SessionNotFoundError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 404
        except InvalidSessionTransitionError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 400
        except Exception as exc:  # noqa: BLE001
            return jsonify({"ok": False, "error": str(exc)}), 500

    @app.post("/api/session/end")
    def end_session() -> Any:
        payload = request.get_json(silent=True) or {}
        session_id = str(payload.get("session_id", "")).strip()
        if not session_id:
            return jsonify({"ok": False, "error": "session_id is required"}), 400
        try:
            data = session_service.end_session(session_id)
            return jsonify({"ok": True, **data})
        except SessionNotFoundError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 404
        except Exception as exc:  # noqa: BLE001
            return jsonify({"ok": False, "error": str(exc)}), 500

    @app.post("/api/session/summary")
    def summary_session() -> Any:
        payload = request.get_json(silent=True) or {}
        session_id = str(payload.get("session_id", "")).strip()
        if not session_id:
            return jsonify({"ok": False, "error": "session_id is required"}), 400
        try:
            data = session_service.generate_summary(session_id)
            return jsonify({"ok": True, **data})
        except SessionNotFoundError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 404
        except InvalidSessionTransitionError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 400
        except Exception as exc:  # noqa: BLE001
            return jsonify({"ok": False, "error": str(exc)}), 500

    @app.post("/api/session/reset")
    def reset_session() -> Any:
        payload = request.get_json(silent=True) or {}
        session_id = str(payload.get("session_id", "")).strip()
        if not session_id:
            return jsonify({"ok": False, "error": "session_id is required"}), 400
        session_service.reset_session(session_id)
        return jsonify({"ok": True})

    return app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run ai-authority-collapse web UI.")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=7860, help="Port to bind (default: 7860)")
    parser.add_argument("--debug", action="store_true", help="Enable Flask debug mode")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    app = create_app()
    print(f"Web UI: http://{args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=args.debug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
