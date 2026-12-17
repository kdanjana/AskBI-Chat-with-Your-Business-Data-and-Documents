import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from agents.graph import run_pipeline

questions = [
    "Who are our top 5 customers by revenue?",
    "What is agentic AI?",
    "Which products are selling the most and what does our AI documentation say about automation?",
]

for q in questions:
    print(f"\n{'='*60}")
    print(f"Q: {q}")
    print(f"{'='*60}")
    answer = run_pipeline(q)
    print(f"A: {answer}")