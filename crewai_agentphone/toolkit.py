"""AgentPhone toolkit for CrewAI."""

from __future__ import annotations

from typing import List, Optional

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from crewai_agentphone.tools import (
    AgentPhoneBuyNumber,
    AgentPhoneCreateAgent,
    AgentPhoneCreateContact,
    AgentPhoneGetConversation,
    AgentPhoneGetTranscript,
    AgentPhoneListAgents,
    AgentPhoneListCalls,
    AgentPhoneListContacts,
    AgentPhoneListConversations,
    AgentPhoneListNumbers,
    AgentPhoneMakeCall,
    AgentPhoneSendSMS,
)

_ALL_TOOLS = {
    "send_sms": AgentPhoneSendSMS,
    "make_call": AgentPhoneMakeCall,
    "get_transcript": AgentPhoneGetTranscript,
    "list_calls": AgentPhoneListCalls,
    "list_conversations": AgentPhoneListConversations,
    "get_conversation": AgentPhoneGetConversation,
    "buy_number": AgentPhoneBuyNumber,
    "list_numbers": AgentPhoneListNumbers,
    "create_agent": AgentPhoneCreateAgent,
    "list_agents": AgentPhoneListAgents,
    "create_contact": AgentPhoneCreateContact,
    "list_contacts": AgentPhoneListContacts,
}


class AgentPhoneToolkit(BaseModel):
    """Toolkit for interacting with AgentPhone telephony APIs.

    Setup:
        Install ``crewai-agentphone`` and set your API key:

        .. code-block:: bash

            pip install crewai-agentphone
            export AGENTPHONE_API_KEY="your-api-key"

    Example:
        .. code-block:: python

            from crewai import Agent
            from crewai_agentphone import AgentPhoneToolkit

            toolkit = AgentPhoneToolkit()

            agent = Agent(
                role="Sales Caller",
                goal="Call leads and send follow-up texts",
                tools=toolkit.get_tools(),
            )

    Use ``selected_tools`` to pick only the tools you need:

        .. code-block:: python

            toolkit = AgentPhoneToolkit(
                selected_tools=["send_sms", "make_call"]
            )
    """

    api_key: Optional[str] = Field(
        default=None,
        description="AgentPhone API key. Falls back to AGENTPHONE_API_KEY env var.",
    )
    selected_tools: Optional[List[str]] = Field(
        default=None,
        description=(
            "Subset of tools to include. Available: "
            + ", ".join(sorted(_ALL_TOOLS.keys()))
            + ". If None, all tools are included."
        ),
    )

    def get_tools(self) -> List[BaseTool]:
        """Return the list of AgentPhone tools."""
        if self.selected_tools is not None:
            unknown = set(self.selected_tools) - set(_ALL_TOOLS.keys())
            if unknown:
                raise ValueError(
                    f"Unknown tools: {unknown}. "
                    f"Available: {sorted(_ALL_TOOLS.keys())}"
                )
            tool_names = self.selected_tools
        else:
            tool_names = list(_ALL_TOOLS.keys())

        return [_ALL_TOOLS[name](api_key=self.api_key) for name in tool_names]
