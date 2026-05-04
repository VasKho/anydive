from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

# load_dotenv()


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    intent: str
    confidence: float
    extracted_data: dict
    response: str


class WeatherIntent(BaseModel):
    """User wants weather information"""

    location: str = Field(description="City or location name")
    timeframe: Literal["today", "tomorrow", "weekly"] = Field(default="today")


class ProductIntent(BaseModel):
    """User wants product information or purchase"""

    product_name: str = Field(description="Name of the product")
    action: Literal["info", "price", "buy"] = Field(
        description="What to do with product"
    )
    quantity: int = Field(default=1, ge=1, le=100)


class SupportIntent(BaseModel):
    """User needs customer support"""

    issue_type: Literal["billing", "technical", "general"] = Field(
        description="Type of issue"
    )
    urgency: Literal["low", "medium", "high"] = Field(default="medium")


# ============================================
# 3. Initialize LLM with Structured Output
# ============================================
llm = ChatOpenAI(
    base_url="http://localhost:8080/v1",
    api_key="",
    model="qwen35-2b",
    temperature=0,
    max_tokens=1000,
)


# Create intent classifier using structured output
class IntentClassification(BaseModel):
    intent: Literal["weather", "product", "support"]
    confidence: float = Field(ge=0, le=1)
    reasoning: str


intent_classifier = llm.with_structured_output(IntentClassification)


# ============================================
# 4. Intent Classification Node
# ============================================
def classify_intent(state: AgentState) -> dict:
    """Analyzes user input and classifies intent"""

    # Get the last user message
    last_message = state["messages"][-1]
    user_input = (
        last_message.content if hasattr(last_message, "content") else str(last_message)
    )

    # Create classification prompt
    system_prompt = """You are an intent classification system. Analyze the user's message and
    classify it into one of three categories:
    - weather: Questions about weather, temperature, forecasts
    - product: Questions about products, pricing, purchases
    - support: Customer support issues, problems, help requests

    Provide a confidence score (0-1) and brief reasoning."""

    try:
        # Get structured classification
        result = intent_classifier.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_input)]
        )

        return {
            "intent": result.intent,
            "confidence": result.confidence,
            "extracted_data": {"reasoning": result.reasoning},
        }
    except Exception as e:
        # Fallback for errors
        return {
            "intent": "support",
            "confidence": 0.5,
            "extracted_data": {"error": str(e)},
        }


# ============================================
# 5. Intent-Specific Nodes
# ============================================
def weather_handler(state: AgentState) -> dict:
    """Handle weather-related queries"""

    user_input = state["messages"][-1].content

    # Extract weather-specific data using structured output
    weather_extractor = llm.with_structured_output(WeatherIntent)

    try:
        weather_data = weather_extractor.invoke(
            [
                SystemMessage(
                    content="Extract weather information from the user's message"
                ),
                HumanMessage(content=user_input),
            ]
        )

        # In production, you'd call a real weather API here
        # This is a mock response
        mock_response = f"🌤️ Weather for {weather_data.location} {weather_data.timeframe}: Sunny, 72°F"

        return {"extracted_data": weather_data.model_dump(), "response": mock_response}
    except Exception as e:
        return {
            "response": f"Could you please specify the location for weather information? (Error: {str(e)})"
        }


def product_handler(state: AgentState) -> dict:
    """Handle product-related queries"""

    user_input = state["messages"][-1].content

    product_extractor = llm.with_structured_output(ProductIntent)

    try:
        product_data = product_extractor.invoke(
            [
                SystemMessage(
                    content="Extract product information from the user's message"
                ),
                HumanMessage(content=user_input),
            ]
        )

        # Mock product database
        products_db = {
            "laptop": {"price": 999, "info": "High-performance laptop with 16GB RAM"},
            "phone": {"price": 699, "info": "Latest smartphone with 5G"},
            "headphones": {
                "price": 199,
                "info": "Noise-cancelling wireless headphones",
            },
        }

        product_key = product_data.product_name.lower()

        if product_data.action == "price":
            response = f"💰 {product_data.product_name.title()}: ${products_db.get(product_key, {}).get('price', 'N/A')}"
        elif product_data.action == "info":
            response = f"📱 {product_data.product_name.title()}: {products_db.get(product_key, {}).get('info', 'Product information not available')}"
        else:  # buy action
            response = f"🛒 Added {product_data.quantity} x {product_data.product_name} to cart! Total: ${products_db.get(product_key, {}).get('price', 0) * product_data.quantity}"

        return {"extracted_data": product_data.model_dump(), "response": response}
    except Exception as e:
        return {
            "response": f"I need more information about which product you're interested in. (Error: {str(e)})"
        }


def support_handler(state: AgentState) -> dict:
    """Handle support queries"""

    user_input = state["messages"][-1].content

    support_extractor = llm.with_structured_output(SupportIntent)

    try:
        support_data = support_extractor.invoke(
            [
                SystemMessage(
                    content="Extract support issue information from the user's message"
                ),
                HumanMessage(content=user_input),
            ]
        )

        # Mock support ticket creation
        ticket_id = f"SUP-{hash(user_input) % 10000:04d}"

        urgency_emojis = {"low": "ℹ️", "medium": "⚠️", "high": "🚨"}
        response = f"{urgency_emojis[support_data.urgency]} Support ticket #{ticket_id} created for {support_data.issue_type} issue. A representative will respond within 24 hours."

        return {"extracted_data": support_data.model_dump(), "response": response}
    except Exception as e:
        return {
            "response": f"I'm here to help! Could you please describe your issue in more detail? (Error: {str(e)})"
        }


# ============================================
# 6. Router Function
# ============================================
def route_by_intent(
    state: AgentState,
) -> Literal["weather_handler", "product_handler", "support_handler"]:
    """Routes to the appropriate handler based on classified intent"""

    intent = state.get("intent", "support")

    # Handle low confidence cases
    confidence = state.get("confidence", 0.0)
    if confidence < 0.6:
        print(
            f"⚠️ Low confidence classification ({confidence:.2f}), defaulting to support"
        )
        return "support_handler"

    # Route to specific handler
    routing_map = {
        "weather": "weather_handler",
        "product": "product_handler",
        "support": "support_handler",
    }

    return routing_map.get(intent, "support_handler")


# ============================================
# 7. Build the Graph
# ============================================
def create_intent_agent():
    """Creates and compiles the intent classification agent"""

    # Initialize graph with state
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("classifier", classify_intent)

    workflow.add_edge(START, "classifier")
    workflow.add_node("weather_handler", weather_handler)
    workflow.add_node("product_handler", product_handler)
    workflow.add_node("support_handler", support_handler)

    # Add edges
    workflow.add_edge(START, "classifier")
    workflow.add_conditional_edges(
        "classifier",
        route_by_intent,
        {
            "weather_handler": "weather_handler",
            "product_handler": "product_handler",
            "support_handler": "support_handler",
        },
    )

    # After each handler, end the graph
    workflow.add_edge("weather_handler", END)
    workflow.add_edge("product_handler", END)
    workflow.add_edge("support_handler", END)

    # Add checkpointer for conversation memory
    memory = MemorySaver()

    # Compile
    return workflow.compile(checkpointer=memory)


def run_intent_agent():
    """Demonstrates the intent classification agent"""

    agent = create_intent_agent()

    # Thread ID for maintaining conversation state
    config = {"configurable": {"thread_id": "user-123"}}

    # Test queries for each intent
    test_queries = [
        "What's the weather like in New York tomorrow?",
        "How much does the laptop cost?",
        "I can't log into my account, please help!",
        "Buy 2 headphones for me",
        "Will it rain in London this week?",
        "My payment was charged twice!",
    ]

    print("=" * 60)
    print("INTENT CLASSIFICATION AGENT DEMO")
    print("=" * 60)

    for query in test_queries:
        print(f"\n👤 User: {query}")

        # Invoke the agent
        result = agent.invoke(
            {"messages": [HumanMessage(content=query)]}, config=config
        )

        # Display results
        print(f"🎯 Classified Intent: {result.get('intent', 'unknown').upper()}")
        print(f"📊 Confidence: {result.get('confidence', 0):.2%}")
        print(f"🤖 Agent: {result.get('response', 'No response generated')}")
        print("-" * 40)


# run_intent_agent()
