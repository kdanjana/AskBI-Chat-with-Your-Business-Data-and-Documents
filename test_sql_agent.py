import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from agents.sql_agent import query_database

questions = [
    "Who are our top 5 customers by revenue?",
    "Which products are selling the most?",
    "How many orders are pending?",
    "What is our total revenue?",
]

for q in questions:
    print(f"\n{'='*50}")
    print(f"Q: {q}")
    print(f"{'='*50}")
    result = query_database(q)
    print(result)