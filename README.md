# Autonomous Self-Improvement Loop

This project implements an autonomous self-improvement loop for an LLM prompt based on Andrej Karpathy's concepts. 

The python script iteratively evaluates generated content against strict assertions (using pure Python checks, not LLMs) and uses the LLM to rewrite the system prompt until all assertions pass.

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

## Running the Optimizer

Simply run:
```bash
python optimizer.py
```

It will execute the loop, evaluate the generation, and use Git to commit or revert versions of `skill.md` based on whether the score improves.
