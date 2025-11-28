"""
LangGraph agent for autonomous quiz solving
Uses Google Gemini 2.5 Flash with tool calling
"""

import os
from typing import Annotated
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from typing_extensions import TypedDict

from tools.web_scraper import get_rendered_html
from tools.download_file import download_file
from tools.code_generate_and_run import run_code
from tools.send_request import post_request
from tools.add_dependencies import add_dependencies


# State definition
class State(TypedDict):
    messages: Annotated[list, add_messages]


# Initialize Gemini model with tools
def create_agent():
    """Create the LLM agent with tools"""
    # Get API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment")

    # Create model with rate limiting
    model = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash-exp",
        google_api_key=api_key,
        temperature=0.1,
        rate_limiter={
            "requests_per_second": 0.15,  # 9 requests per minute
        },
    )

    # Define tools
    tools = [
        get_rendered_html,
        download_file,
        run_code,
        post_request,
        add_dependencies,
    ]

    # Bind tools to model
    model_with_tools = model.bind_tools(tools)

    return model_with_tools, tools


def should_continue(state: State):
    """Determine if we should continue or end"""
    messages = state["messages"]
    last_message = messages[-1]

    # If there are no tool calls, we're done
    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return END

    return "tools"


def call_model(state: State):
    """Call the LLM with current state"""
    model_with_tools, _ = create_agent()
    messages = state["messages"]

    # Add system message with instructions
    system_message = """You are an autonomous agent that solves data analysis quizzes.

Your workflow:
1. Use get_rendered_html to fetch and render the quiz page
2. Extract the quiz question and instructions from the HTML
3. Identify the submit URL (always provided in the quiz)
4. Determine what data needs to be downloaded or processed
5. Use download_file for any files mentioned
6. Use run_code to analyze data, process files, or generate visualizations
7. If you need Python packages, use add_dependencies first
8. Calculate or generate the answer in the correct format
9. Use post_request to submit your answer to the submit URL
10. Check the response - if there's a new URL, repeat from step 1

Important:
- The quiz page HTML contains base64-encoded content that renders via JavaScript
- Extract links, submit URLs, and instructions carefully
- Answers can be: numbers, strings, booleans, JSON objects, or base64 images
- If answer is wrong and you get a new URL, move to that URL
- Continue until no new URL is provided
- You have 3 minutes per quiz chain
- Always include email, secret, url, and answer in post_request

Be autonomous and methodical. Solve each step carefully."""

    response = model_with_tools.invoke([
        {"role": "system", "content": system_message},
        *messages
    ])

    return {"messages": [response]}


def create_graph():
    """Create the LangGraph workflow"""
    _, tools = create_agent()

    # Create graph
    workflow = StateGraph(State)

    # Add nodes
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(tools))

    # Add edges
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", should_continue, ["tools", END])
    workflow.add_edge("tools", "agent")

    # Compile
    app = workflow.compile()
    return app


def run_agent(quiz_url: str, email: str, secret: str):
    """
    Run the autonomous agent on a quiz URL
    
    Args:
        quiz_url: Initial quiz URL to solve
        email: Student email for submission
        secret: Secret key for authentication
    """
    print(f"\n{'='*60}")
    print(f"🤖 Starting agent for quiz: {quiz_url}")
    print(f"{'='*60}\n")

    try:
        # Create the graph
        app = create_graph()

        # Initial state with quiz URL and credentials
        initial_message = f"""Solve this quiz: {quiz_url}

Use these credentials for all submissions:
- email: {email}
- secret: {secret}

Start by fetching the quiz page with get_rendered_html."""

        initial_state = {
            "messages": [HumanMessage(content=initial_message)]
        }

        # Run the agent
        config = {
            "recursion_limit": 200,  # Allow long quiz chains
        }

        final_state = app.invoke(initial_state, config)

        print(f"\n{'='*60}")
        print("✅ Agent completed")
        print(f"{'='*60}\n")

        # Print final messages
        for msg in final_state["messages"][-5:]:
            if hasattr(msg, "content") and msg.content:
                print(f"{msg.type}: {msg.content[:200]}...")

        return final_state

    except Exception as e:
        print(f"\n❌ Agent failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise