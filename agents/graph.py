from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from decouple import config
from agents.sql_agent import query_database
from documents.search import search_documents


# ── LLM ───────────────────────────────────────────────────────
llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    openai_api_key=config('OPENAI_API_KEY')
)


# ── State ──────────────────────────────────────────────────────
class ResearchState(TypedDict):
    question:      str
    use_db:        bool
    use_docs:      bool
    db_results:    Optional[str]
    doc_results:   Optional[str]
    final_answer:  Optional[str]


# ── Node 1: Supervisor ─────────────────────────────────────────
def supervisor_node(state: ResearchState) -> ResearchState:
    prompt = f"""You are a routing assistant for a Business Intelligence system.

You have two data sources:
1. DATABASE - live business data: customers, orders, products, revenue, sales, inventory
2. DOCUMENTS - uploaded files by the user: any topic the user has uploaded including AI, technology, policies, reports, manuals, research papers, or any other subject

IMPORTANT RULES:
- If the question could possibly be answered by an uploaded document, use DOCUMENTS
- Only use OUT_OF_SCOPE for questions that are clearly real-time or live data requests 
  (current weather, live sports scores, breaking news, stock prices right now)
- When in doubt, choose DOCUMENTS — the user may have uploaded relevant content
- If question needs both live business numbers AND document knowledge, use BOTH

Question: {state['question']}

Reply with ONLY one word:
DATABASE, DOCUMENTS, BOTH, or OUT_OF_SCOPE
"""
    response = llm.invoke(prompt)
    decision = response.content.strip().upper()

    print(f"[Supervisor] Raw: '{response.content}' | Decision: '{decision}'")

    state['use_db']   = decision in ['DATABASE', 'BOTH']
    state['use_docs'] = decision in ['DOCUMENTS', 'BOTH']

    if decision == 'OUT_OF_SCOPE':
        state['final_answer'] = (
            "I can only answer questions about your business data "
            "(customers, orders, products, revenue) or your uploaded documents. "
            "For real-time information like weather or news, please use a dedicated service."
        )

    return state


# ── Node 2: SQL Agent ──────────────────────────────────────────
def sql_agent_node(state: ResearchState) -> ResearchState:
    """Queries the live database if needed."""
    if state['use_db']:
        print("[SQL Agent] Querying database...")
        state['db_results'] = query_database(state['question'])
    return state


# ── Node 3: Document Agent ─────────────────────────────────────
def doc_agent_node(state: ResearchState) -> ResearchState:
    """Searches uploaded documents if needed."""
    if state['use_docs']:
        print("[Doc Agent] Searching documents...")
        chunks = search_documents(state['question'])
        if chunks:
            state['doc_results'] = "\n\n".join(
                f"[{c['document_name']} - chunk {c['chunk_index']}]\n{c['text']}"
                for c in chunks
            )
        else:
            state['doc_results'] = "No relevant documents found."
    return state


# ── Node 4: Writer ─────────────────────────────────────────────
def writer_node(state: ResearchState) -> ResearchState:
    """Combines results into a final answer."""
    context_parts = []

    if state.get('db_results'):
        context_parts.append(f"DATABASE RESULTS:\n{state['db_results']}")

    if state.get('doc_results'):
        context_parts.append(f"DOCUMENT RESULTS:\n{state['doc_results']}")

    context = "\n\n".join(context_parts)

    prompt = f"""You are a helpful business intelligence assistant.

Using the following information, answer the user's question clearly and concisely.
Always mention whether your answer comes from the database, documents, or both.

{context}

Question: {state['question']}

Answer:"""

    response = llm.invoke(prompt)
    state['final_answer'] = response.content.strip()
    print("[Writer] Answer generated.")
    return state

# ── Routing function ───────────────────────────────────────────
def route_after_supervisor(state: ResearchState) -> str:
    """
    If supervisor already set final_answer (out of scope),
    skip agents and go straight to END.
    Otherwise continue to sql_agent.
    """
    if state.get('final_answer'):
        return "end"
    return "sql_agent"


# ── Build the Graph ────────────────────────────────────────────
def build_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("supervisor",   supervisor_node)
    graph.add_node("sql_agent",    sql_agent_node)
    graph.add_node("doc_agent",    doc_agent_node)
    graph.add_node("writer",       writer_node)

    graph.set_entry_point("supervisor")
      # Conditional edge — skip agents if out of scope
    graph.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "sql_agent": "sql_agent",
            "end":       END
        }
    )

    # graph.add_edge("supervisor", "sql_agent")
    graph.add_edge("sql_agent",  "doc_agent")
    graph.add_edge("doc_agent",  "writer")
    graph.add_edge("writer",     END)

    return graph.compile()


# ── Run pipeline ───────────────────────────────────────────────
pipeline = build_graph()


def run_pipeline(question: str) -> str:
    """Main entry point — takes a question, returns an answer."""
    result = pipeline.invoke({
        'question':     question,
        'use_db':       False,
        'use_docs':     False,
        'db_results':   None,
        'doc_results':  None,
        'final_answer': None,
    })
    return result['final_answer']