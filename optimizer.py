import os
import json
import re
import subprocess
from openai import OpenAI


def evaluate(text, assertions):
    results = {}
    passed = 0
    total = len(assertions)

    if "max_words" in assertions:
        word_count = len(text.split())
        res = word_count <= assertions["max_words"]
        results["max_words"] = res
        if res:
            passed += 1

    if "no_em_dashes" in assertions:
        res = "—" not in text and "–" not in text
        results["no_em_dashes"] = res
        if res:
            passed += 1

    if "no_question_at_end" in assertions:
        res = not text.strip().endswith("?")
        results["no_question_at_end"] = res
        if res:
            passed += 1

    if "min_hashtags" in assertions:
        hashtags = re.findall(r"#\w+", text)
        res = len(hashtags) >= assertions["min_hashtags"]
        results["min_hashtags"] = res
        if res:
            passed += 1

    return results, passed / total if total > 0 else 1.0


def main():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Please set the OPENAI_API_KEY environment variable.")
        return

    client = OpenAI(api_key=api_key)

    with open("eval/evals.json", "r") as f:
        evals = json.load(f)

    test_case = evals["test_cases"][0]
    prompt = test_case["prompt"]
    assertions = test_case["assertions"]

    with open("skill.md", "r") as f:
        skill_content = f.read().strip()

    best_score = -1.0

    for iteration in range(10):  # limit to 10 iterations
        print(f"\n--- Iteration {iteration + 1} ---")

        # Generate post
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": skill_content},
                {"role": "user", "content": prompt},
            ],
        )
        post = response.choices[0].message.content
        print(f"Generated Post:\n{post}\n")

        # Evaluate
        results, score = evaluate(post, assertions)
        print(f"Evaluation Results: {results}")
        print(f"Score: {score}")

        if score == 1.0:
            print("Success! Perfect score reached.")
            if score > best_score:
                subprocess.run(["git", "add", "skill.md"], check=True)
                subprocess.run(
                    ["git", "commit", "-m", f"Auto-improvement: score {score}"],
                    check=True,
                )
            break

        if score > best_score:
            print(f"New best score ({score} > {best_score})! Committing skill.md...")
            subprocess.run(["git", "add", "skill.md"], check=True)
            subprocess.run(
                ["git", "commit", "-m", f"Auto-improvement: score {score}"], check=True
            )
            best_score = score
        else:
            print(
                f"Score ({score}) did not improve upon best ({best_score}). Reverting skill.md..."
            )
            subprocess.run(["git", "checkout", "skill.md"], check=True)
            with open("skill.md", "r") as f:
                skill_content = f.read().strip()

        # Identify failed rules to improve prompt
        failed_rules = [k for k, v in results.items() if not v]
        if failed_rules:
            print(f"Failed rules: {failed_rules}. Asking LLM to improve the prompt...")
            improvement_prompt = (
                f"You are a prompt engineer improving a system prompt. The current system prompt is:\n"
                f"'''\n{skill_content}\n'''\n\n"
                f"When given the user prompt: '{prompt}', it generated a response that failed the following rules: {failed_rules}.\n"
                "Rewrite the system prompt to explicitly enforce these rules and prevent these failures. "
                "Keep the original intent but add explicit instructions. Return ONLY the new system prompt text without markdown backticks."
            )

            imp_response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": improvement_prompt}],
            )

            new_skill_content = imp_response.choices[0].message.content.strip()
            # Clean up markdown code blocks if any
            if new_skill_content.startswith("```"):
                new_skill_content = re.sub(
                    r"^```[\w]*\n|```$", "", new_skill_content
                ).strip()

            with open("skill.md", "w") as f:
                f.write(new_skill_content)

            skill_content = new_skill_content
            print(f"Proposed new skill.md:\n{skill_content}")


if __name__ == "__main__":
    main()
