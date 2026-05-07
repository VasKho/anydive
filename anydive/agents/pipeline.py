from typing import AsyncGenerator

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from anydive.agents import (
    DefaultAnsweringAgent,
    DomainSearchAgent,
    IntentExtractionAgent,
    ResponseRefinementAgent,
)
from anydive.agents.models import AgentState


class AgentPipeline:
    def __init__(self):
        self.agent = self.create_intent_agent()

    def create_intent_agent(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("classifier", IntentExtractionAgent.run)
        workflow.add_node("domain_finder", DomainSearchAgent.run)
        workflow.add_node("refine_answer", ResponseRefinementAgent.run)
        workflow.add_node("default_answering", DefaultAnsweringAgent.run)

        workflow.add_edge(START, "classifier")
        workflow.add_conditional_edges(
            "classifier",
            lambda state: state.get("intent", "unknown"),
            {
                "find_domains": "domain_finder",
                "refine": "refine_answer",
                "unknown": "default_answering",
            },
        )

        workflow.add_edge("domain_finder", END)
        workflow.add_edge("refine_answer", END)
        workflow.add_edge("default_answering", END)

        return workflow.compile(checkpointer=MemorySaver())

    async def run(self, state: AgentState) -> AsyncGenerator[str, None]:
        config = {"configurable": {"thread_id": "user-123"}}
        async for chunk in self.agent.astream(
            state, config=config, stream_mode="custom", version="v2"
        ):
            if chunk["type"] == "custom":
                yield chunk["data"]

    async def get_state(self):
        config = {"configurable": {"thread_id": "user-123"}}
        return await self.agent.aget_state(config)
