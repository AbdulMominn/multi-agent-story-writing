# Multi-Agent Story Writing

A Python storytelling system that coordinates specialized agents using a local Ollama model.

## Overview

The user supplies a genre, tone, writing style and main idea. The orchestrator creates a plot, develops characters and scenes, and passes the result to an editor before combining the story output.

## Technology stack

- Python
- Ollama with `ministral-3:8b`
- Requests and Python dotenv
- Jupyter notebook interface

## Agent workflow

1. The plot agent develops the outline and scene summaries.
2. The character agent creates character information.
3. The scene agent develops scenes from the inputs.
4. The editor agent edits the generated material.
5. The orchestrator combines and saves the story.

## Local setup

### Prerequisites

- Python 3.10 or later
- Ollama installed and available on the command line
- The `ministral-3:8b` model

From the repository root

```bash
ollama pull ministral-3:8b
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install python-dotenv ollama jupyter
```

The additional packages are used by the source or notebook and are not all listed in `requirements.txt`.

## Run

Start Jupyter from the repository root

```bash
jupyter notebook
```

Open `GenerateStory.ipynb` and follow its cells. The orchestrator prompts for the story inputs and saves generated material. Review the notebook and output paths before running it.

## Project structure

```text
StoryOchestrator/     Story workflow orchestration
agents/
  PlotAgent/          Plot and scene outline
  CharacterAgent/     Character generation
  SceneAgent/         Scene generation
  EditorAgent/        Editing
  Base.py             Shared agent definitions
llm/                  Ollama startup helpers
GenerateStory.ipynb    Notebook entry point
```
