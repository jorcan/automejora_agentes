# Multi-Skill Autonomous Framework

This project implements an autonomous self-improvement loop for multiple LLM system prompts (skills), inspired by Andrej Karpathy's concepts. 

The python framework iteratively evaluates generated content against strict assertions (using pure Python checks, not LLMs) and uses the LLM to rewrite the system prompt until all assertions pass.

> 📚 **Para una guía completa en español sobre qué skills existen, cómo utilizarlas y la metodología de automejora, lee el archivo [DOCUMENTACION_SKILLS.md](DOCUMENTACION_SKILLS.md).**

## Architecture

* **`active_skills/`**: Contains subdirectories for each active skill (e.g., `linkedin_bot/`). Each directory holds:
  * `skill.md`: The system prompt for that skill.
  * `evals.json`: A JSON file defining test cases and pure-python assertions.
* **`use_skill.py`**: A CLI tool that allows you to directly invoke and chat with a trained skill.
* **`optimizer.py`**: A batch processor that iterates over all skills in `active_skills/`, runs the improvement loop, and uses Git to commit versions of `skill.md` based on whether the score improves.
* **`create_skill.py <description>`**: A CLI tool that uses an LLM to generate a new skill (`skill.md` and `evals.json`).
* **`ingest_skills.py`**: A script to ingest raw skills from cloned repositories, automatically structuring them into the `active_skills/` framework.

## Prerequisites

Ensure you have a modern Python environment.
1. Install requirements:
```bash
pip install -r requirements.txt
```

2. Export your OpenAI API Key:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

## Creating a New Skill

You can generate a new skill using a natural language description:
```bash
python create_skill.py "A twitter thread writer that uses short sentences and no hashtags"
```

## Running the Optimizer

Simply run:
```bash
python optimizer.py
```

It will process all skills in `active_skills/`. For each skill, it evaluates the generation and commits improvements to Git (`git commit -m "Auto-improvement: <skill_name> score <score>"`).

### New CLI Arguments for Optimizer
You can control the optimizer using the following flags:
* `--start HH:MM` / `--end HH:MM`: Define a time window to constrain when the optimizer is allowed to run (useful for scheduled nightly background runs).
* `--skills skill1,skill2`: Only run the optimizer for specific skills.
* Interactive mode: If no specific skills are passed and you run the optimizer interactively, it will prompt you to select the skills you want to optimize.

## Universal Router: ask.py

Instead of calling specific skills directly, you can use the new universal router `ask.py`. This script intelligently routes your natural language queries to the appropriate skill automatically:
```bash
python ask.py "Write a linkedin post about AI"
```

## Version History

### v1.0.0
* **Intelligent Routing (`ask.py`)**: Universal natural language router to automatically select the right skill.
* **Time Windows**: Control optimizer execution via `--start` and `--end` flags.
* **Interactive Skill Selection**: Easily select which skills to optimize using `--skills` or interactive prompts.
* **Breadth-First Training**: Improved training loop logic across all skills.
* **Git Batch Commits**: Optimizations to how git commits are handled to prevent clutter.
* **Ingestion Engine**: Robust tool to ingest raw skills from cloned repositories.
