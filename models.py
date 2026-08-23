from enum import Enum

class MatchResult(Enum):
    MATCH = "match"
    NO_MATCH = "no_match"
    NEEDS_MANUAL_REVIEW = "needs_manual_review"