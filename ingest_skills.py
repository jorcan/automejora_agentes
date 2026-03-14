import os
import json
import argparse
import glob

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

        if len(content) <= 50:
            print(f"File {filepath} is too short to be a skill. Skipping.")
            continue

        processed_count += 1

        parent_dir = os.path.basename(os.path.dirname(filepath))
        skill_name = parent_dir.replace("-", "_")
        if not skill_name:
            skill_name = "unknown_skill"

        cleaned_prompt = content

        target_dir = os.path.join("active_skills", skill_name)
        if os.path.exists(target_dir):
            print(
                f"Skill '{skill_name}' already exists at {target_dir}. Duplicate skipped."
            )
            continue

        print(f"Found new skill: {skill_name}. Generating evals...")

        evals_parsed = {
            "test_cases": [
                {
                    "prompt": "Test this skill",
                    "assertions": {"is_not_empty": "len(text) > 0"},
                }
            ]
        }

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
