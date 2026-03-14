with open("optimizer.py", "r") as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if "imp_if client is None:" in line:
        new_lines.append("            if client is None:\n")
        new_lines.append("                imp_response = mock_llm_call()\n")
        new_lines.append("            else:\n")
        new_lines.append("                imp_response = client.chat.completions.create(\n")
    elif "response = mock_llm_call()" in line and "imp_if" not in "".join(lines) and "imp_response" not in line and new_lines and "imp_" in new_lines[-1]: # gross hack, let me just rewrite the file safely
        pass # skip
    else:
        new_lines.append(line)
