import os
import sys
import argparse

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


def main():
    parser = argparse.ArgumentParser(
        description="Invoca una skill de Kilo para realizar una tarea."
    )
    parser.add_argument(
        "skill_name",
        help="El nombre de la skill a invocar (ej. linkedin_bot, invoice_organizer)",
    )
    parser.add_argument("prompt", help="La petición o tarea a realizar")
    args = parser.parse_args()

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print(
            "Error: OPENAI_API_KEY no está configurada. Por favor, configúrala para invocar la skill en un LLM real."
        )
        print('Ejemplo: export OPENAI_API_KEY="sk-..."')
        sys.exit(1)

    skill_path = os.path.join("active_skills", args.skill_name, "skill.md")
    if not os.path.exists(skill_path):
        print(
            f"Error: La skill '{args.skill_name}' no existe en la carpeta active_skills/."
        )
        sys.exit(1)

    with open(skill_path, "r", encoding="utf-8") as f:
        system_prompt = f.read().strip()

    print(f"Invocando la skill '{args.skill_name}'...\n")
    client = OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": args.prompt},
        ],
    )

    print("=" * 40)
    print(response.choices[0].message.content)
    print("=" * 40)


if __name__ == "__main__":
    main()
