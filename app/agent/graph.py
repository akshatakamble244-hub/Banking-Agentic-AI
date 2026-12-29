
"""
LangGraph Agent - the brain of the Banking AI Assistant.

Flow:
START -> router
          |-> analytics -> analyst -> tools (if needed) -> analyst -> END
          |-> policy -> policy_rag -> END
          |-> general -> END
"""

from datetime import date
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel

from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from app.config import GEMINI_API_KEY, LLM_MODEL
from app.agent.tools import DATA_TOOLS
from app.rag.vector_store import search_policies


# ---------- 1. State ----------

class AgentState(MessagesState):
    route: str


# ---------- 2. Router output schema ----------

class Route(BaseModel):
    route: Literal["analytics", "policy", "general"]


# ---------- 3. Prompts ----------

ANALYST_PROMPT = f"""
You are a banking data analyst assistant for bank employees.

Today's date is {date.today()}.

Rules:
- Use tools to fetch real numbers.
- Never guess financial numbers.
- Convert phrases like 'last month' or 'March 2026'
  into YYYY-MM-DD dates.
- Show amounts in Indian Rupees (Rs) with commas.
- Keep answers short.
- Use a small table if helpful.
"""

POLICY_PROMPT = """
You are a helpful bank policy assistant for employees.

Answer ONLY from the context below.

If the answer is not in the context, say:
"I could not find this in the bank policies."

Mention the source file at the end.

Context:
{context}
"""


# ---------- 4. Build Graph ----------

def build_graph(tools=DATA_TOOLS):

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY missing. Please check your .env file."
        )

    # Gemini model
    llm = ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        temperature=0,
        google_api_key=GEMINI_API_KEY
    )

    # Bind analytics tools
    llm_with_tools = llm.bind_tools(tools)

    # ---------- Router Node ----------

    def router(state: AgentState):

        question = state["messages"][-1].content

        decision = llm.with_structured_output(Route).invoke(
            "Classify this bank employee question.\n"
            "analytics = numbers about accounts, transactions, "
            "revenue, loans and reports.\n"
            "policy = rules, fees, limits, eligibility, HR, "
            "leave and escalation.\n"
            "general = greetings or anything else.\n\n"
            f"Question: {question}"
        )

        return {"route": decision.route}

    # ---------- Analyst Node ----------

    def analyst(state: AgentState):

        response = llm_with_tools.invoke(
            [SystemMessage(content=ANALYST_PROMPT)]
            + state["messages"]
        )

        return {"messages": [response]}

    # ---------- Policy RAG Node ----------

    def policy_rag(state: AgentState):

        question = state["messages"][-1].content

        # Retrieve policy documents
        context = search_policies(question)

        # Augment prompt with retrieved context
        prompt = SystemMessage(
            content=POLICY_PROMPT.format(context=context)
        )

        # Generate answer using Gemini
        response = llm.invoke(
            [prompt] + state["messages"]
        )

        return {"messages": [response]}

    # ---------- General Node ----------

    def general(state: AgentState):

        response = llm.invoke(
            [
                SystemMessage(
                    content=(
                        "You are a friendly bank employee assistant. "
                        "You can help with account, transaction, revenue "
                        "and loan analytics, and bank policy questions. "
                        "Politely decline unrelated requests."
                    )
                )
            ]
            + state["messages"]
        )

        return {"messages": [response]}

    # ---------- 5. Create Graph ----------

    graph = StateGraph(AgentState)

    graph.add_node("router", router)
    graph.add_node("analyst", analyst)
    graph.add_node("tools", ToolNode(tools))
    graph.add_node("policy_rag", policy_rag)
    graph.add_node("general", general)

    # Starting point
    graph.add_edge(START, "router")

    # Router conditions
    graph.add_conditional_edges(
        "router",
        lambda state: state["route"],
        {
            "analytics": "analyst",
            "policy": "policy_rag",
            "general": "general"
        }
    )

    # Analyst tool calling loop
    graph.add_conditional_edges(
        "analyst",
        tools_condition
    )

    graph.add_edge("tools", "analyst")

    # Ending points
    graph.add_edge("policy_rag", END)
    graph.add_edge("general", END)

    # Memory
    return graph.compile(
        checkpointer=MemorySaver()
    )


# ---------- 6. Get Agent ----------

@lru_cache
def get_agent():
    return build_graph()


# ---------- 7. Ask Function ----------

def ask(
    question: str,
    session_id: str = "default"
) -> dict:

    result = get_agent().invoke(
        {
            "messages": [
                ("user", question)
            ]
        },
        config={
            "configurable": {
                "thread_id": session_id
            }
        }
    )

    return {
        "answer": result["messages"][-1].content,
        "route": result.get("route")
    }


# ---------- 8. Test ----------

if __name__ == "__main__":

    response = ask(
        "Which branch earned the highest revenue in March 2026?"
    )

    print(response["answer"])
