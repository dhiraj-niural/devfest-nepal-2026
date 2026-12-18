"""Wire up your first multimodal quiz. Run python3 build.py after each edit."""
from lab import start, checkpoint
from challenge import choose

gemma, audio, image = start()

# 1. Replace None with gemma.hear(audio)
words = None
checkpoint(1, words)

# 2. Replace None with gemma.see(image)
routes = None
checkpoint(2, routes)

# 3. Connect both results. Call gemma.quiz(routes, words)
quiz = None
checkpoint(3, quiz)

print("Gemma chose", quiz["fastest"])
print("My key chose", choose(routes, quiz["offline"], quiz["fastest"]))
