import os
def load_env():
    import os
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    if k and v:
                        os.environ[k] = v
load_env()

import sys
import argparse

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


def mock_routing(prompt, available_skills):
    """Un enrutador heurístico simple por si no hay API Key configurada"""
    prompt_lower = prompt.lower()
    for skill in available_skills:
        skill_clean = skill.replace("_", " ").replace("-", " ")
        if skill_clean in prompt_lower:
            return skill

    # Algunas reglas heurísticas manuales para las skills que sabemos que existen
    if "linkedin" in prompt_lower or "post" in prompt_lower:
        return "linkedin_bot"
    if "factura" in prompt_lower or "invoice" in prompt_lower:
        return "invoice_organizer"

    return available_skills[0] if available_skills else "none"


def mock_execution(system_prompt, prompt):
    """Una ejecución simulada por si no hay API Key configurada"""
    return f"[Modo Simulado - Sin API Key]\nEjecutando la instrucción con el prompt del sistema:\n{system_prompt[:100]}...\n\nRespuesta simulada para: {prompt}"


def main():
    parser = argparse.ArgumentParser(
        description="Pídele a Kilo lo que quieras. Él elegirá automáticamente la mejor skill."
    )
    parser.add_argument(
        "prompt",
        help="Tu petición en lenguaje natural (ej. 'Escribe un post de LinkedIn sobre IA')",
    )
    args = parser.parse_args()

    skills_dir = "active_skills"
    if not os.path.exists(skills_dir):
        print("Error: No se encontró el directorio active_skills/.")
        sys.exit(1)

    available_skills = [
        d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d))
    ]

    if not available_skills:
        print("Error: No hay skills disponibles en active_skills/.")
        sys.exit(1)

    print("🔍 Analizando tu intención...")
    api_key = os.environ.get("OPENAI_API_KEY")

    if not api_key:
        print("⚠️  No hay OPENAI_API_KEY. Usando el enrutador local/heurístico.")
        chosen_skill = mock_routing(args.prompt, available_skills)
    else:
        client = OpenAI(api_key=api_key)
        routing_prompt = f"""
        Eres un enrutador inteligente. Lee la petición del usuario y elige la habilidad más apropiada de la lista.
        Skills disponibles: {", ".join(available_skills)}
        
        Si ninguna encaja bien, responde exactamente con la palabra 'none'.
        Tu respuesta debe ser ÚNICAMENTE el nombre de la skill, sin puntuación ni texto extra.
        
        Petición del usuario: "{args.prompt}"
        """
        try:
            route_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": routing_prompt}],
                temperature=0,
            )
            chosen_skill = route_response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error al llamar a OpenAI para enrutamiento: {e}")
            chosen_skill = mock_routing(args.prompt, available_skills)

    if chosen_skill not in available_skills:
        print(
            f"⚠️ No encontré una skill específica para tu petición. Usaré el asistente general."
        )
        system_prompt = "Eres un asistente de IA muy útil y capaz."
    else:
        print(f"🎯 Skill seleccionada automáticamente: '{chosen_skill}'")
        skill_path = os.path.join(skills_dir, chosen_skill, "skill.md")
        with open(skill_path, "r", encoding="utf-8") as f:
            system_prompt = f.read().strip()

    print("⏳ Ejecutando...\n")
    print("=" * 50)

    if not api_key:
        print(mock_execution(system_prompt, args.prompt))
    else:
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": args.prompt},
                ],
            )
            print(response.choices[0].message.content)
        except Exception as e:
            print(f"Error al generar la respuesta: {e}")

    print("=" * 50)


if __name__ == "__main__":
    main()
