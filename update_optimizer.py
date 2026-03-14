import re

with open("optimizer.py", "r") as f:
    content = f.read()

# Add mock function
mock_code = """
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
            
    # Occasionally pass the assertion
    if random.random() > 0.5:
        return MockResponse("This is a sufficiently long mock response that should pass the assertion.")
    else:
        return MockResponse("Short.")
"""
content = content.replace("def evaluate(text, assertions):", mock_code + "\n\ndef evaluate(text, assertions):")

# Modify process_skill to use mock if client is None
content = content.replace(
    "response = client.chat.completions.create(",
    "if client is None:\n            response = mock_llm_call()\n        else:\n            response = client.chat.completions.create("
)
content = content.replace(
    "imp_response = client.chat.completions.create(",
    "if client is None:\n                imp_response = mock_llm_call()\n            else:\n                imp_response = client.chat.completions.create("
)

# Modify main to not exit if no api_key
main_code_old = """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Please set the OPENAI_API_KEY environment variable.")
        return

    client = OpenAI(api_key=api_key)
"""
main_code_new = """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("No OPENAI_API_KEY set. Using mock LLM calls.")
        client = None
    else:
        client = OpenAI(api_key=api_key)
"""
content = content.replace(main_code_old, main_code_new)

with open("optimizer.py", "w") as f:
    f.write(content)
