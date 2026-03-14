with open("optimizer.py", "r") as f:
    content = f.read()

content = content.replace('"commit",', '"commit", "--allow-empty",')
content = content.replace("check=True", "check=False")

with open("optimizer.py", "w") as f:
    f.write(content)
