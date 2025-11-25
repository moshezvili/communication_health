"""Test conversation normalization."""

from communication_health.domain.models import Conversation, Turn
from communication_health.domain.normalization import (
    auto_detect_and_parse,
    normalize_conversation,
    parse_chat_log,
    parse_meeting_transcript,
)


def test_normalize_conversation():
    """Test conversation normalization."""
    conversation = Conversation(
        id="test-1",
        channel_type="meeting",
        turns=[
            Turn(speaker="Alice", text="Hello everyone"),
            Turn(speaker="Bob", text="Hi Alice"),
        ],
    )
    
    normalized = normalize_conversation(conversation)
    
    assert "Alice" in normalized
    assert "Bob" in normalized
    assert "Hello everyone" in normalized
    assert "Hi Alice" in normalized


def test_parse_meeting_transcript():
    """Test meeting transcript parsing."""
    transcript = """
    Alice: Hello everyone, let's start.
    Bob: Thanks for organizing this.
    Charlie: Agreed, let's dive in.
    """
    
    conversation = parse_meeting_transcript(transcript, "test-meeting")
    
    assert conversation.id == "test-meeting"
    assert conversation.channel_type == "meeting"
    assert len(conversation.turns) == 3
    assert conversation.turns[0].speaker == "Alice"
    assert conversation.turns[1].speaker == "Bob"


def test_parse_chat_log():
    """Test chat log parsing."""
    chat = """
    [10:30:15] Alice: Hey team
    [10:31:20] Bob: Hi Alice
    [10:32:05] Charlie: Morning everyone
    """
    
    conversation = parse_chat_log(chat, "test-chat")
    
    assert conversation.id == "test-chat"
    assert conversation.channel_type == "chat"
    assert len(conversation.turns) == 3


def test_auto_detect():
    """Test auto-detection of conversation type."""
    # Meeting format
    meeting_text = "Alice: Hello\nBob: Hi"
    conv = auto_detect_and_parse(meeting_text, "test")
    assert conv.channel_type == "meeting"
    
    # Chat format
    chat_text = "[10:30] Alice: Hello\n[10:31] Bob: Hi"
    conv = auto_detect_and_parse(chat_text, "test")
    assert conv.channel_type == "chat"
