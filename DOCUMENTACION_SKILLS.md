# 🧠 Documentación y Guía de Uso del Framework Kilo (Multi-Skill)

Este documento detalla todas las habilidades (Skills) actualmente entrenadas en el sistema, cómo invocarlas para utilizarlas en tu trabajo diario, y el proceso completo para mejorarlas continuamente.

---

## 🛠️ Habilidades Activas y Casos de Uso

Actualmente, el framework Kilo tiene incorporadas y activadas las siguientes habilidades en la carpeta `active_skills/`:

### 1. `linkedin_bot`
*   **Caso de uso:** Redactar publicaciones para LinkedIn que sean profesionales, directas y enfocadas en tecnología y automatización.
*   **Reglas de éxito (Evals):** 
    *   No debe superar un máximo de palabras predefinido.
    *   No debe contener guiones largos (`—` o `–`).
    *   No debe terminar la última frase con una pregunta.
    *   Debe contener un mínimo de hashtags.

### 2. `invoice_organizer`
*   **Caso de uso:** Asistente especializado en leer texto o datos crudos y organizarlos en un formato estructurado de facturas (Invoice Organizer).
*   **Reglas de éxito (Evals):**
    *   Comprobar que la respuesta devuelve un texto lo suficientemente extenso y estructurado como para ser un registro de facturas válido (verificado mediante longitud `len(text) > 10`).

*(Nota: En cada ejecución nueva de `ingest_skills.py` se sumarán decenas de habilidades nuevas de tu repositorio de skills clonado).*

---

## 🚀 Cómo Invocar (Utilizar) una Skill

Para usar una habilidad que ya está entrenada o en tu catálogo sin necesidad de modificar el código, hemos creado un nuevo script llamado `use_skill.py`.

### Prerrequisitos
Debes configurar una clave de API (OpenAI u otro proveedor compatible que hayas configurado) en tu terminal:
```bash
export OPENAI_API_KEY="sk-tu-clave-aqui"
```

### Ejecución
Llama al script pasándole 2 parámetros: **el nombre de la skill** y **lo que quieres que haga** (tu prompt):

```bash
python use_skill.py "linkedin_bot" "Escribe sobre cómo usar Kilo para automatizar agentes de IA"
```

El script cargará mágicamente la última versión perfeccionada del `skill.md` (el *System Prompt*) y ejecutará tu petición aplicando toda la sabiduría automejorada.

---

## 📈 Proceso para Mejorar los Resultados (El Bucle Karpathy)

El corazón de este framework es que las habilidades se pulen solas a base de fallar y corregirse en un entorno seguro (pruebas unitarias para Prompts).

Si notas que una skill (`ej. linkedin_bot`) está fallando o dando resultados mediocres, así es como la mejoras:

### Paso 1: Endurece el Examen (`evals.json`)
El agente solo mejorará aquello que pueda medir. 
Ve a `active_skills/linkedin_bot/evals.json` y añade una nueva regla que sea un hecho comprobable matemáticamente con código Python. Por ejemplo:

```json
"assertions": {
  "no_emojis": "'😊' not in text",
  "has_bullet_points": "'- ' in text"
}
```

### Paso 2: Despierta al Optimizador (`optimizer.py`)
No tienes que reescribir la habilidad tú mismo. Deja que Kilo lo haga:

```bash
python optimizer.py
```

**¿Qué hará Kilo?**
1. Ejecutará el Prompt actual de la skill.
2. Analizará si pasa tu nueva regla (`no_emojis`).
3. Al fallar, el modelo LLM reescribirá el `skill.md` (sus propias instrucciones) añadiendo la orden: *"IMPORTANTE: No uses emojis en absoluto"*.
4. Hará una nueva prueba.
5. Si aprueba, hará un `git commit` guardando esta mejora para siempre en el repositorio. Si no, lo revertirá (`git checkout`) y probará otro enfoque.

---

## 🏗️ Cómo Generar Nuevas Skills desde Cero

Si no encuentras lo que buscas en los repositorios clonados, puedes pedirle al generador que te cree una nueva habilidad con sus reglas de testeo integradas:

```bash
python create_skill.py "Quiero un agente experto en traducir código de Python a Rust manteniendo la seguridad de memoria"
```

Esto generará automáticamente `active_skills/rust_translator/skill.md` y un `evals.json` listo para que lo optimices.
