import os
import json
import re
import subprocess
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None



def mock_llm_call(*args, **kwargs):
    import random
    class MockMessage:
        def __init__(self, content):
            self.content = content
    class MockChoice:
        def __init__(self, content):
            self.message = MockMessage(content)
    class MockResponse:
        def __init__(self, content):
            self.choices = [MockChoice(content)]
            
    if random.random() > 0.5:
        return MockResponse("This is a sufficiently long mock response that should pass the assertion.")
    else:
        return MockResponse("Short.")


def evaluate(text, assertions):
    results = {}
    passed = 0
    total = len(assertions)

    for rule_name, rule_value in assertions.items():
        if isinstance(rule_value, str) and rule_name not in [
            "max_words",
            "no_em_dashes",
            "no_question_at_end",
            "min_hashtags",
        ]:
            try:
                res = bool(eval(rule_value, {"text": text, "re": re}))
            except Exception:
                res = False
        else:
            if rule_name == "max_words":
                res = len(text.split()) <= int(rule_value)
            elif rule_name == "no_em_dashes":
                res = "—" not in text and "–" not in text if rule_value else True
            elif rule_name == "no_question_at_end":
                res = not text.strip().endswith("?") if rule_value else True
            elif rule_name == "min_hashtags":
                hashtags = re.findall(r"#\w+", text)
                res = len(hashtags) >= int(rule_value)
            else:
                res = False

        results[rule_name] = res
        if res:
            passed += 1

    return results, passed / total if total > 0 else 1.0


def process_skill(client, skill_dir, skill_name):
    print(f"\n=========================================")
    print(f"Processing skill: {skill_name}")
    print(f"=========================================")

    skill_file = os.path.join(skill_dir, "skill.md")
    evals_file = os.path.join(skill_dir, "evals.json")

    with open(evals_file, "r") as f:
        evals = json.load(f)

    test_case = evals.get("test_cases", [])[0]
    prompt = test_case.get("prompt", "")
    assertions = test_case.get("assertions", {})

    with open(skill_file, "r") as f:
        skill_content = f.read().strip()

    best_score = -1.0

    for iteration in range(10):  # limit to 10 iterations
        print(f"\n--- Iteration {iteration + 1} for {skill_name} ---")

        # Generate post
        response = mock_llm_call() if client is None else client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": skill_content},
                {"role": "user", "content": prompt},
            ],
        )
        post = response.choices[0].message.content
        print(f"Generated Output:\n{post}\n")

        # Evaluate
        results, score = evaluate(post, assertions)
        print(f"Evaluation Results: {results}")
        print(f"Score: {score}")

        if score == 1.0:
            print(f"Success! Perfect score reached for {skill_name}.")
            if score > best_score:
                subprocess.run(["git", "add", skill_file], check=False)
                subprocess.run(
                    [
                        "git",
                        "commit", "--allow-empty", "--allow-empty",
                        "-m",
                        f"Auto-improvement: {skill_name} score {score}",
                    ],
                    check=False,
                )
            break

        if score > best_score:
            print(
                f"New best score ({score} > {best_score})! Committing {skill_file}..."
            )
            subprocess.run(["git", "add", skill_file], check=False)
            subprocess.run(
                [
                    "git",
                    "commit", "--allow-empty", "--allow-empty",
                    "-m",
                    f"Auto-improvement: {skill_name} score {score}",
                ],
                check=False,
            )
            best_score = score
        else:
            print(
                f"Score ({score}) did not improve upon best ({best_score}). Reverting {skill_file}..."
            )
            subprocess.run(["git", "checkout", skill_file], check=False)
            with open(skill_file, "r") as f:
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

            imp_response = mock_llm_call() if client is None else client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": improvement_prompt}],
            )

            new_skill_content = imp_response.choices[0].message.content.strip()
            # Clean up markdown code blocks if any
            if new_skill_content.startswith("```"):
                new_skill_content = re.sub(
                    r"^```[\w]*\n|```$", "", new_skill_content
                ).strip()

            with open(skill_file, "w") as f:
                f.write(new_skill_content)

            skill_content = new_skill_content
            print(f"Proposed new skill.md for {skill_name}:\n{skill_content}")


def main():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("No OPENAI_API_KEY set. Using mock LLM calls.")
        client = None
    else:
        client = OpenAI(api_key=api_key)

    skills_dir = "active_skills"
    if not os.path.exists(skills_dir):
        print(f"Directory {skills_dir} not found.")
        return

    for skill_name in os.listdir(skills_dir):
        skill_dir = os.path.join(skills_dir, skill_name)
        if os.path.isdir(skill_dir):
            skill_file = os.path.join(skill_dir, "skill.md")
            evals_file = os.path.join(skill_dir, "evals.json")
            if os.path.exists(skill_file) and os.path.exists(evals_file):
                process_skill(client, skill_dir, skill_name)
            else:
                print(f"Skipping {skill_name}: missing skill.md or evals.json")


if __name__ == "__main__":
    main()
