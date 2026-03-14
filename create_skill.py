import os
import sys
import json
import argparse
import re
from openai import OpenAI


def main():
    parser = argparse.ArgumentParser(
        description="Generate a new skill (skill.md and evals.json) based on a description."
    )
    parser.add_argument(
        "description", type=str, help="Description of the skill to create"
    )
    args = parser.parse_args()

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Please set the OPENAI_API_KEY environment variable.")
        sys.exit(1)

    client = OpenAI(api_key=api_key)

    print(f"Generating skill for description: '{args.description}'...")

    prompt = (
        "You are an expert AI system engineer. I need you to generate a skill configuration based on this description:\n"
        f"'{args.description}'\n\n"
        "Please provide the output as a JSON object with three keys:\n"
        "1. 'name': a short, snake_case name for the skill directory (e.g., 'twitter_thread_writer').\n"
        "2. 'skill_md': the system prompt text that will go into skill.md to instruct the LLM.\n"
        "3. 'evals_json': a JSON object containing a 'test_cases' list. Each test case needs a 'prompt' and 'assertions'. "
        "The assertions should be a dictionary where keys are rule names and values are either python string expressions evaluating to boolean (e.g. \"'word' in text.lower()\") "
        "or integers for specific hardcoded rules like 'max_words' or 'min_hashtags'. The expressions can use 'text' as a variable containing the output text, and 're' for regex.\n\n"
        "Return strictly valid JSON."
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content
    try:
        data = json.loads(content)
        skill_name = data["name"]
        skill_md = data["skill_md"]
        evals_json = data["evals_json"]
    except Exception as e:
        print(f"Error parsing LLM response: {e}")
        print("Response was:", content)
        sys.exit(1)

    skill_dir = os.path.join("active_skills", skill_name)
    os.makedirs(skill_dir, exist_ok=True)

    skill_file = os.path.join(skill_dir, "skill.md")
    with open(skill_file, "w") as f:
        f.write(skill_md)

    evals_file = os.path.join(skill_dir, "evals.json")
    with open(evals_file, "w") as f:
        json.dump(evals_json, f, indent=2)

    print(f"Successfully created skill '{skill_name}' in {skill_dir}/")
    print(f"Generated {skill_file} and {evals_file}")


if __name__ == "__main__":
    main()
