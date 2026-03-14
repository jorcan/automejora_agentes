with open("optimizer.py", "r") as f:
    content = f.read()

content = content.replace("from openai import OpenAI", "try:\n    from openai import OpenAI\nexcept ImportError:\n    OpenAI = None")
with open("optimizer.py", "w") as f:
    f.write(content)
