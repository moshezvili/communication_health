"""Schema definitions and constants."""

from typing import Literal

# Dimension IDs
DimensionId = Literal[
    "structural_balance",
    "semantic_coherence",
    "affective_safety",
    "responsivity",
    "clarity_actionability",
    "risk_conflict",
]

# Conversation types
ConversationType = Literal["email", "chat", "meeting"]

# Context types
ContextType = Literal[
    "internal_team",
    "sales_call",
    "support",
    "executive",
    "customer_feedback",
    "performance_review",
    "unknown",
]

# Dimension labels
DIMENSION_LABELS = {
    "structural_balance": "Structural Balance & Inclusivity",
    "semantic_coherence": "Semantic Coherence & Shared Understanding",
    "affective_safety": "Affective Safety & Respect",
    "responsivity": "Responsivity & Listening",
    "clarity_actionability": "Clarity, Focus & Actionability",
    "risk_conflict": "Risk, Conflict & Misalignment",
}

# Score scale descriptions
SCORE_SCALE = {
    1: "Poor - significant issues requiring immediate attention",
    2: "Below Average - notable concerns that should be addressed",
    3: "Average - acceptable but with room for improvement",
    4: "Good - generally healthy with minor areas for enhancement",
    5: "Excellent - exemplary communication with no significant issues",
}
