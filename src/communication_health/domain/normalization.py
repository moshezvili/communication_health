"""Normalization functions to convert raw inputs into Conversation objects."""

import re

from communication_health.domain.models import Conversation, Turn


def normalize_conversation(
    conversation: Conversation,
) -> str:
    """
    Normalize a Conversation object into a plain-text transcript.
    
    Args:
        conversation: The conversation to normalize
        
    Returns:
        A formatted string representation of the conversation
    """
    lines = []
    
    for turn in conversation.turns:
        timestamp_str = ""
        if turn.timestamp:
            timestamp_str = f" [{turn.timestamp.strftime('%Y-%m-%d %H:%M:%S')}]"
        
        # Clean up the text (remove extra whitespace, blank lines)
        clean_text = re.sub(r'\s+', ' ', turn.text.strip())
        
        lines.append(f"{turn.speaker}{timestamp_str}: {clean_text}")
    
    return "\n".join(lines)


def parse_email_thread(email_text: str, conversation_id: str) -> Conversation:
    """
    Parse an email thread into a Conversation object.
    
    Expected format:
        From: sender@example.com
        To: recipient@example.com
        Subject: ...
        Date: ...
        
        Email body...
        
        ---
        
        From: another@example.com
        ...
    
    Args:
        email_text: Raw email thread text
        conversation_id: Unique identifier for this conversation
        
    Returns:
        Conversation object
    """
    # Simple parser - in production, use email.parser
    turns = []
    messages = email_text.split("---")
    
    for msg in messages:
        if not msg.strip():
            continue
            
        lines = msg.strip().split("\n")
        sender = "Unknown"
        body_start = 0
        
        # Extract headers
        for i, line in enumerate(lines):
            if line.startswith("From:"):
                sender = line.split(":", 1)[1].strip()
            elif line.startswith("Date:"):
                pass  # Could parse date if needed
            elif line.strip() == "":
                body_start = i + 1
                break
        
        # Extract body
        body = "\n".join(lines[body_start:]).strip()
        
        if body:
            turn = Turn(
                speaker=sender,
                text=body,
                timestamp=None,  # Could parse date_str if needed
            )
            turns.append(turn)
    
    return Conversation(
        id=conversation_id,
        channel_type="email",
        turns=turns,
    )


def parse_chat_log(chat_text: str, conversation_id: str) -> Conversation:
    """
    Parse a chat log into a Conversation object.
    
    Expected format:
        [HH:MM:SS] Username: message text
        [HH:MM:SS] Another User: more text
    
    Args:
        chat_text: Raw chat log text
        conversation_id: Unique identifier for this conversation
        
    Returns:
        Conversation object
    """
    turns = []
    
    # Pattern: [timestamp] username: message
    pattern = r'\[([^\]]+)\]\s+([^:]+):\s*(.+)'
    
    for line in chat_text.split("\n"):
        line = line.strip()
        if not line:
            continue
            
        match = re.match(pattern, line)
        if match:
            timestamp_str, speaker, text = match.groups()
            
            turn = Turn(
                speaker=speaker.strip(),
                text=text.strip(),
                timestamp=None,  # Could parse timestamp_str if needed
            )
            turns.append(turn)
    
    return Conversation(
        id=conversation_id,
        channel_type="chat",
        turns=turns,
    )


def parse_meeting_transcript(transcript_text: str, conversation_id: str) -> Conversation:
    """
    Parse a meeting transcript into a Conversation object.
    
    Expected format:
        Speaker 1: Hello everyone...
        Speaker 2: Thanks for joining...
        Speaker 1: Let's discuss...
    
    Args:
        transcript_text: Raw meeting transcript text
        conversation_id: Unique identifier for this conversation
        
    Returns:
        Conversation object
    """
    turns = []
    
    # Pattern: Speaker Name: message
    pattern = r'^([^:]+):\s*(.+)$'
    
    for line in transcript_text.split("\n"):
        line = line.strip()
        if not line:
            continue
            
        match = re.match(pattern, line)
        if match:
            speaker, text = match.groups()
            
            turn = Turn(
                speaker=speaker.strip(),
                text=text.strip(),
            )
            turns.append(turn)
    
    return Conversation(
        id=conversation_id,
        channel_type="meeting",
        turns=turns,
    )


def auto_detect_and_parse(text: str, conversation_id: str) -> Conversation:
    """
    Auto-detect conversation type and parse accordingly.
    
    Args:
        text: Raw conversation text
        conversation_id: Unique identifier for this conversation
        
    Returns:
        Conversation object
    """
    # Simple heuristics for detection
    if "From:" in text and "To:" in text:
        return parse_email_thread(text, conversation_id)
    elif re.search(r'\[\d{2}:\d{2}', text):  # Timestamp format [HH:MM]
        return parse_chat_log(text, conversation_id)
    else:
        return parse_meeting_transcript(text, conversation_id)
