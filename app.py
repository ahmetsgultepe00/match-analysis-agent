"""
Flask web application — the user-facing interface (Stop 4).

A user pastes free-form match text into a box, clicks "Analyze", and gets the
tactical analysis back. The retry and step-gate logic all live in agent.py;
this file only connects the web page to the pipeline.

Run locally:
    python app.py
then open http://127.0.0.1:5000 in a browser.
"""

import logging

from flask import Flask, render_template, request

import agent

app = Flask(__name__)
log = logging.getLogger("app")


def analysis_to_sections(analysis_text: str):
    """
    Split the fixed-format analysis (three '## Heading' blocks) into a list of
    {"title": ..., "body": ...} so the template can render them as cards.
    Falls back to a single block if the format is unexpected.
    """
    sections = []
    current = None
    for line in analysis_text.splitlines():
        line = line.rstrip()
        if line.startswith("## "):
            if current:
                sections.append(current)
            current = {"title": line[3:].strip(), "body": ""}
        elif current is not None and line.strip():
            current["body"] += (line.strip() + " ")
    if current:
        sections.append(current)
    if not sections:
        sections = [{"title": "Analiz", "body": analysis_text}]
    return sections


@app.route("/", methods=["GET", "POST"])
def index():
    raw_text = ""
    sections = None
    error = None

    if request.method == "POST":
        raw_text = request.form.get("match_data", "")
        result = agent.run_pipeline(raw_text)
        if result["ok"]:
            sections = analysis_to_sections(result["analysis"])
        else:
            error = result["error"]

    return render_template("index.html", raw_text=raw_text, sections=sections, error=error)


if __name__ == "__main__":
    # debug=True gives helpful error pages while developing.
    app.run(debug=True)
