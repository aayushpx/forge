"""Flask entry point for the FORGE web application."""

from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from agents import sanitize_error
from workflow import ForgeWorkflowError, run_workflow_sync


app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/forge")
def forge_idea():
    payload = request.get_json(silent=True) or {}
    idea = str(payload.get("idea", "")).strip()
    if not idea:
        return jsonify({"success": False, "error": "Please enter a project idea before forging."}), 400

    try:
        result = run_workflow_sync(idea)
        return jsonify(result)
    except ForgeWorkflowError as exc:
        return jsonify({"success": False, "stage": exc.stage, "error": sanitize_error(exc)}), 500
    except Exception as exc:  # noqa: BLE001 - never expose raw tracebacks to the frontend
        return jsonify({"success": False, "stage": "server", "error": f"Unexpected server error: {sanitize_error(exc)}"}), 500


if __name__ == "__main__":
    print("FORGE running at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
