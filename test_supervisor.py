import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from langchain_openai import ChatOpenAI
from decouple import config

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    openai_api_key=config('OPENAI_API_KEY')
)

questions = [
    "What is agentic AI?",
    "Who are our top 5 customers?",
    "What is the weather in Hyderabad?",
    "What does the document say about automation?",
]

for q in questions:
    prompt = f"""You are a routing assistant for a Business Intelligence system.

You have two data sources:
1. DATABASE - live business data: customers, orders, products, revenue, sales, inventory
2. DOCUMENTS - uploaded files: policies, reports, manuals, agreements, procedures

Question: {q}

Reply with ONLY one word — no explanation, no punctuation, nothing else:
- DATABASE
- DOCUMENTS  
- BOTH
- OUT_OF_SCOPE

Only use OUT_OF_SCOPE for questions about weather, news, sports, or general knowledge 
that have nothing to do with business data or documents.
"""
    response = llm.invoke(prompt)
    print(f"Q: {q}")
    print(f"Decision: '{response.content.strip()}'")
    print()