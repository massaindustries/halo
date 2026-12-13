"""IL CUSTODE writeup Space: render the submission writeup, nothing else.

CPU only. The model runs are on HuggingFace Jobs; this Space exists so the
writeup is public without a sign-in, as the competition requires.
"""

from pathlib import Path

import gradio as gr

DOC = Path(__file__).parent / "WRITEUP.md"

with gr.Blocks(title="IL CUSTODE") as demo:
    gr.Markdown(DOC.read_text(encoding="utf-8"))

if __name__ == "__main__":
    demo.launch()
