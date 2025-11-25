"""Heuristic metrics computed without LLMs."""

import re

from communication_health.domain.models import Conversation, HeuristicFeatures, SpeakerStats


def compute_gini_coefficient(values: list[float]) -> float:
    """
    Compute Gini coefficient for a list of values.
    
    Returns a value between 0 (perfect equality) and 1 (perfect inequality).
    
    Args:
        values: List of numeric values
        
    Returns:
        Gini coefficient
    """
    if not values or len(values) == 0:
        return 0.0
    
    sorted_values = sorted(values)
    n = len(sorted_values)
    cumsum = 0.0
    
    for i, value in enumerate(sorted_values):
        cumsum += (i + 1) * value
    
    total = sum(sorted_values)
    if total == 0:
        return 0.0
    
    return (2 * cumsum) / (n * total) - (n + 1) / n


def count_words(text: str) -> int:
    """Count words in text."""
    return len(text.split())


def count_questions(text: str) -> int:
    """Count question marks in text."""
    return text.count("?")


def has_next_step_markers(text: str) -> bool:
    """
    Check if text contains explicit next-step or action markers.
    
    Args:
        text: Text to check
        
    Returns:
        True if next-step markers found
    """
    markers = [
        r'\bnext steps?\b',
        r'\baction items?\b',
        r'\bto-?do\b',
        r'\bdeadline\b',
        r'\bby\s+\w+day\b',  # by Monday, by Friday, etc.
        r'\bdue\b',
        r'\bowner\b',
        r'\bassignee\b',
        r'\bresponsible\b',
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in markers)


def has_conflict_markers(text: str) -> bool:
    """
    Check if text contains conflict or disagreement markers.
    
    Args:
        text: Text to check
        
    Returns:
        True if conflict markers found
    """
    markers = [
        r'\bdisagree\b',
        r'\bconcern(ed)?\b',
        r'\bworried\b',
        r'\bproblem\b',
        r'\bissue\b',
        r"\bdon'?t think\b",
        r"\bwon'?t work\b",
        r"\bcan'?t accept\b",
        r'\bobjection\b',
        r'\bhowever\b',
        r'\bbut\b',
    ]
    
    text_lower = text.lower()
    return any(re.search(pattern, text_lower) for pattern in markers)


def compute_heuristics(conversation: Conversation) -> HeuristicFeatures:
    """
    Compute heuristic features from a conversation.
    
    Args:
        conversation: The conversation to analyze
        
    Returns:
        HeuristicFeatures object with computed metrics
    """
    # Collect per-speaker stats
    speaker_data = {}
    total_words = 0
    total_turns = len(conversation.turns)
    num_questions = 0
    full_text = []
    
    for turn in conversation.turns:
        speaker = turn.speaker
        word_count = count_words(turn.text)
        questions = count_questions(turn.text)
        
        if speaker not in speaker_data:
            speaker_data[speaker] = {"turns": 0, "words": 0}
        
        speaker_data[speaker]["turns"] += 1
        speaker_data[speaker]["words"] += word_count
        
        total_words += word_count
        num_questions += questions
        full_text.append(turn.text)
    
    # Build speaker stats
    speakers = []
    word_counts = []
    
    for speaker, data in speaker_data.items():
        share = data["words"] / total_words if total_words > 0 else 0.0
        
        speakers.append(
            SpeakerStats(
                speaker=speaker,
                turns=data["turns"],
                word_count=data["words"],
                share_of_words=share,
            )
        )
        word_counts.append(data["words"])
    
    # Compute metrics
    gini = compute_gini_coefficient(word_counts)
    max_share = max(word_counts) / total_words if total_words > 0 else 0.0
    question_ratio = num_questions / total_turns if total_turns > 0 else 0.0
    
    full_conversation_text = " ".join(full_text)
    has_next_steps = has_next_step_markers(full_conversation_text)
    has_conflict = has_conflict_markers(full_conversation_text)
    
    return HeuristicFeatures(
        total_turns=total_turns,
        total_words=total_words,
        speakers=speakers,
        gini_participation=gini,
        max_speaker_share=max_share,
        num_questions=num_questions,
        question_ratio=question_ratio,
        has_explicit_next_steps=has_next_steps,
        has_conflict_markers=has_conflict,
    )
