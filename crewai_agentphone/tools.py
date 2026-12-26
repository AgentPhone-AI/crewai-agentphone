"""AgentPhone tools for CrewAI."""

from __future__ import annotations

import dataclasses
import json
from typing import Any, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Input schemas
# ---------------------------------------------------------------------------


class SendSMSInput(BaseModel):
    """Input for sending an SMS message."""

    number_id: str = Field(description="The ID of the phone number to send from.")
    to_number: str = Field(
        description="The recipient phone number in E.164 format (e.g. +14155551234)."
    )
    body: str = Field(description="The text message body to send.")


class MakeCallInput(BaseModel):
    """Input for making an outbound phone call."""

    agent_id: str = Field(description="The ID of the agent to make the call.")
    to_number: str = Field(
        description="The phone number to call in E.164 format (e.g. +14155551234)."
    )
    topic: str = Field(
        description="The topic or purpose of the call. The AI agent will converse about this topic."
    )
    initial_greeting: Optional[str] = Field(
        default=None,
        description="Optional greeting the agent says when the call connects.",
    )


class GetTranscriptInput(BaseModel):
    """Input for getting a call transcript."""

    call_id: str = Field(description="The ID of the call to get the transcript for.")


class ListCallsInput(BaseModel):
    """Input for listing calls."""

    limit: int = Field(default=20, description="Maximum number of calls to return.")
    status: Optional[str] = Field(
        default=None,
        description="Filter by status: 'completed', 'in-progress', or 'failed'.",
    )
    direction: Optional[str] = Field(
        default=None,
        description="Filter by direction: 'inbound' or 'outbound'.",
    )


class ListConversationsInput(BaseModel):
    """Input for listing conversations."""

    limit: int = Field(
        default=20, description="Maximum number of conversations to return."
    )


class GetConversationInput(BaseModel):
    """Input for getting a conversation with messages."""

    conversation_id: str = Field(description="The ID of the conversation to retrieve.")
    message_limit: int = Field(
        default=50, description="Maximum number of messages to include."
    )


class BuyNumberInput(BaseModel):
    """Input for buying a phone number."""

    country: str = Field(
        description="Two-letter country code (e.g. 'US', 'CA', 'GB')."
    )
    area_code: Optional[str] = Field(
        default=None,
        description="Preferred area code (US/CA only, e.g. '415').",
    )
    agent_id: Optional[str] = Field(
        default=None,
        description="Optional agent ID to attach the number to immediately.",
    )


class ListNumbersInput(BaseModel):
    """Input for listing phone numbers."""

    limit: int = Field(
        default=20, description="Maximum number of phone numbers to return."
    )


class CreateAgentInput(BaseModel):
    """Input for creating an AI phone agent."""

    name: str = Field(description="Name for the agent.")
    description: Optional[str] = Field(
        default=None, description="Description of the agent's purpose."
    )
    system_prompt: Optional[str] = Field(
        default=None,
        description="System prompt for the agent when using hosted voice mode.",
    )
    voice: Optional[str] = Field(
        default=None,
        description="Voice to use (e.g. 'alloy', 'nova', 'echo', 'shimmer').",
    )
    voice_mode: Optional[str] = Field(
        default=None,
        description="Voice mode: 'webhook' (default) or 'hosted'.",
    )


class ListAgentsInput(BaseModel):
    """Input for listing agents."""

    limit: int = Field(default=20, description="Maximum number of agents to return.")


class CreateContactInput(BaseModel):
    """Input for creating a contact."""

    phone_number: str = Field(
        description="Contact phone number in E.164 format (e.g. +14155551234)."
    )
    name: str = Field(description="Contact name.")
    email: Optional[str] = Field(default=None, description="Contact email address.")
    notes: Optional[str] = Field(default=None, description="Notes about the contact.")


class ListContactsInput(BaseModel):
    """Input for listing contacts."""

    search: Optional[str] = Field(
        default=None,
        description="Search filter by name or phone number.",
    )
    limit: int = Field(default=50, description="Maximum number of contacts to return.")


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _make_client(api_key: str | None) -> Any:
    """Create an AgentPhone client."""
    from agentphone import AgentPhone

    return AgentPhone(api_key=api_key) if api_key else AgentPhone()


def _to_plain(obj: Any) -> Any:
    """json.dumps fallback: SDK models are dataclasses, often nested in lists."""
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return dataclasses.asdict(obj)
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if hasattr(obj, "__dict__"):
        return obj.__dict__
    return str(obj)


def _serialize(obj: Any) -> str:
    """Serialize an API response to a JSON string."""
    return json.dumps(obj, default=_to_plain)


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


class AgentPhoneSendSMS(BaseTool):
    name: str = "agentphone_send_sms"
    description: str = (
        "Send an SMS text message to a phone number. "
        "Requires the sender number ID, recipient phone number in E.164 format, "
        "and the message body."
    )
    args_schema: Type[BaseModel] = SendSMSInput
    api_key: Optional[str] = None

    def _run(self, number_id: str, to_number: str, body: str) -> str:
        client = _make_client(self.api_key)
        result = client.messages.send(
            number_id=number_id, to_number=to_number, body=body
        )
        return _serialize(result)


class AgentPhoneMakeCall(BaseTool):
    name: str = "agentphone_make_call"
    description: str = (
        "Make an outbound phone call using an AI agent. "
        "The agent will have an AI-powered conversation about the given topic. "
        "Requires an agent ID, destination phone number, and conversation topic."
    )
    args_schema: Type[BaseModel] = MakeCallInput
    api_key: Optional[str] = None

    def _run(
        self,
        agent_id: str,
        to_number: str,
        topic: str,
        initial_greeting: Optional[str] = None,
    ) -> str:
        client = _make_client(self.api_key)
        result = client.calls.make_conversation(
            agent_id=agent_id,
            to_number=to_number,
            topic=topic,
            initial_greeting=initial_greeting,
        )
        return _serialize(result)


class AgentPhoneGetTranscript(BaseTool):
    name: str = "agentphone_get_transcript"
    description: str = (
        "Get the full transcript of a completed phone call. "
        "Returns the conversation as a list of turns with role and content."
    )
    args_schema: Type[BaseModel] = GetTranscriptInput
    api_key: Optional[str] = None

    def _run(self, call_id: str) -> str:
        client = _make_client(self.api_key)
        result = client.calls.get_transcript(call_id=call_id)
        return _serialize(result)


class AgentPhoneListCalls(BaseTool):
    name: str = "agentphone_list_calls"
    description: str = (
        "List recent phone calls. Can filter by status "
        "(completed, in-progress, failed) and direction (inbound, outbound)."
    )
    args_schema: Type[BaseModel] = ListCallsInput
    api_key: Optional[str] = None

    def _run(
        self,
        limit: int = 20,
        status: Optional[str] = None,
        direction: Optional[str] = None,
    ) -> str:
        client = _make_client(self.api_key)
        result = client.calls.list(limit=limit, status=status, direction=direction)
        return _serialize(result)


class AgentPhoneListConversations(BaseTool):
    name: str = "agentphone_list_conversations"
    description: str = (
        "List recent SMS conversations sorted by most recent activity."
    )
    args_schema: Type[BaseModel] = ListConversationsInput
    api_key: Optional[str] = None

    def _run(self, limit: int = 20) -> str:
        client = _make_client(self.api_key)
        result = client.conversations.list(limit=limit)
        return _serialize(result)


class AgentPhoneGetConversation(BaseTool):
    name: str = "agentphone_get_conversation"
    description: str = (
        "Get a specific SMS conversation including its recent messages."
    )
    args_schema: Type[BaseModel] = GetConversationInput
    api_key: Optional[str] = None

    def _run(self, conversation_id: str, message_limit: int = 50) -> str:
        client = _make_client(self.api_key)
        result = client.conversations.get(
            conversation_id=conversation_id, message_limit=message_limit
        )
        return _serialize(result)


class AgentPhoneBuyNumber(BaseTool):
    name: str = "agentphone_buy_number"
    description: str = (
        "Buy (provision) a new SMS-enabled phone number. "
        "Specify a country code (e.g. 'US') and optionally an area code."
    )
    args_schema: Type[BaseModel] = BuyNumberInput
    api_key: Optional[str] = None

    def _run(
        self,
        country: str,
        area_code: Optional[str] = None,
        agent_id: Optional[str] = None,
    ) -> str:
        client = _make_client(self.api_key)
        result = client.numbers.buy(
            country=country, area_code=area_code, agent_id=agent_id
        )
        return _serialize(result)


class AgentPhoneListNumbers(BaseTool):
    name: str = "agentphone_list_numbers"
    description: str = "List all phone numbers associated with the account."
    args_schema: Type[BaseModel] = ListNumbersInput
    api_key: Optional[str] = None

    def _run(self, limit: int = 20) -> str:
        client = _make_client(self.api_key)
        result = client.numbers.list(limit=limit)
        return _serialize(result)


class AgentPhoneCreateAgent(BaseTool):
    name: str = "agentphone_create_agent"
    description: str = (
        "Create a new AI phone agent that can make and receive calls. "
        "Provide a name and optionally a system prompt, voice, and voice mode."
    )
    args_schema: Type[BaseModel] = CreateAgentInput
    api_key: Optional[str] = None

    def _run(
        self,
        name: str,
        description: Optional[str] = None,
        system_prompt: Optional[str] = None,
        voice: Optional[str] = None,
        voice_mode: Optional[str] = None,
    ) -> str:
        client = _make_client(self.api_key)
        kwargs: dict[str, Any] = {"name": name}
        if description is not None:
            kwargs["description"] = description
        if system_prompt is not None:
            kwargs["system_prompt"] = system_prompt
        if voice is not None:
            kwargs["voice"] = voice
        if voice_mode is not None:
            kwargs["voice_mode"] = voice_mode
        result = client.agents.create(**kwargs)
        return _serialize(result)


class AgentPhoneListAgents(BaseTool):
    name: str = "agentphone_list_agents"
    description: str = "List all AI phone agents associated with the account."
    args_schema: Type[BaseModel] = ListAgentsInput
    api_key: Optional[str] = None

    def _run(self, limit: int = 20) -> str:
        client = _make_client(self.api_key)
        result = client.agents.list(limit=limit)
        return _serialize(result)


class AgentPhoneCreateContact(BaseTool):
    name: str = "agentphone_create_contact"
    description: str = (
        "Create a new contact with a phone number and name. "
        "Optionally include email and notes."
    )
    args_schema: Type[BaseModel] = CreateContactInput
    api_key: Optional[str] = None

    def _run(
        self,
        phone_number: str,
        name: str,
        email: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> str:
        client = _make_client(self.api_key)
        result = client.contacts.create(
            phone_number=phone_number, name=name, email=email, notes=notes
        )
        return _serialize(result)


class AgentPhoneListContacts(BaseTool):
    name: str = "agentphone_list_contacts"
    description: str = (
        "List contacts. Optionally search by name or phone number."
    )
    args_schema: Type[BaseModel] = ListContactsInput
    api_key: Optional[str] = None

    def _run(self, search: Optional[str] = None, limit: int = 50) -> str:
        client = _make_client(self.api_key)
        result = client.contacts.list(search=search, limit=limit)
        return _serialize(result)
