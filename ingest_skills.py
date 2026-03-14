import os
import json
import argparse
import glob
from openai import OpenAI

IGNORED_FILES = {"readme.md", "contributing.md", "license.md", "changelog.md"}


def main():
    parser = argparse.ArgumentParser(
        description="Ingest markdown skills from skills/ directory"
    )
    parser.add_argument(
        "--limit", type=int, default=10, help="Maximum number of files to process"
    )
    args = parser.parse_args()

    # Ensure active_skills directory exists
    os.makedirs("active_skills", exist_ok=True)

    client = OpenAI()

    # Find markdown files
    md_files = glob.glob("skills/**/*.md", recursive=True)
    processed_count = 0

    print(
        f"Found {len(md_files)} markdown files in skills/. Limit set to {args.limit}."
    )

    for filepath in md_files:
        if processed_count >= args.limit:
            print("Reached processing limit.")
            break

        basename = os.path.basename(filepath).lower()
        if basename in IGNORED_FILES:
            continue

        print(f"\nProcessing file: {filepath}")

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            print(f"Failed to read {filepath}: {e}")
            continue

        if not content.strip():
            print("File is empty, skipping.")
            continue

        processed_count += 1

        # 1st API Call: Parse & Clean
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                response_format={"type": "json_object"},
                messages=[
                    {
                        "role": "system",
                        "content": 'Analyze the text to determine if it is a system prompt, agent instruction, or skill definition. Return JSON strictly matching this schema: {"is_skill": boolean, "skill_name": "snake_case_name", "cleaned_prompt": "string"}',
                    },
                    {"role": "user", "content": content},
                ],
            )

            result_json = response.choices[0].message.content
            parsed = json.loads(result_json)
        except Exception as e:
            print(f"Failed to parse skill with LLM for {filepath}: {e}")
            continue

        is_skill = parsed.get("is_skill", False)
        skill_name = parsed.get("skill_name", "")
        cleaned_prompt = parsed.get("cleaned_prompt", "")

        if not is_skill:
            print(f"File {filepath} is not identified as a skill. Skipping.")
            continue

        if not skill_name:
            print(f"Skill name missing in response for {filepath}. Skipping.")
            continue

        target_dir = os.path.join("active_skills", skill_name)
        if os.path.exists(target_dir):
            print(
                f"Skill '{skill_name}' already exists at {target_dir}. Duplicate skipped."
            )
            continue

        print(f"Found new skill: {skill_name}. Generating evals...")

        # 2nd API Call: Generate Evals
        try:
            eval_response = client.chat.completions.create(
                model="gpt-4o-mini",
                response_format={"type": "json_object"},
                messages=[
                    {
                        "role": "system",
                        "content": 'You are generating a pure-Python evals.json test suite for an agent skill. Provide test cases to evaluate the skill output. Return JSON strictly matching this schema: {"test_cases": [{"prompt": "A hypothetical user prompt testing the skill", "assertions": ["len(text) > 0", "\'keyword\' in text"]}]}. The assertions must be valid Python expressions evaluating to True/False, where the agent\'s output is available as the variable `text`.',
                    },
                    {
                        "role": "user",
                        "content": f"Generate evals for this skill:\n\n{cleaned_prompt}",
                    },
                ],
            )
            evals_json_text = eval_response.choices[0].message.content
            evals_parsed = json.loads(evals_json_text)
        except Exception as e:
            print(f"Failed to generate evals for {skill_name}: {e}")
            continue

        # Save files
        try:
            os.makedirs(target_dir, exist_ok=True)

            with open(os.path.join(target_dir, "skill.md"), "w", encoding="utf-8") as f:
                f.write(cleaned_prompt)

            with open(
                os.path.join(target_dir, "evals.json"), "w", encoding="utf-8"
            ) as f:
                json.dump(evals_parsed, f, indent=2)

            print(f"Successfully ingested '{skill_name}'.")
        except Exception as e:
            print(f"Failed to save files for {skill_name}: {e}")


if __name__ == "__main__":
    main()
