"""
Emotion taxonomy and hypothesis templates for zero-shot classification.

Defines 20 emotion labels across 3 categories:
- Primary emotions (7): Core emotional states
- Secondary emotions (8): Social comparison and motivation
- Cognitive patterns (5): Reasoning styles
"""

# Complete emotion taxonomy
EMOTIONS = {
    # PRIMARY EMOTIONS
    "malicious_envy": {
        "description": "Destructive envy with desire to harm or reduce others' success",
        "templates": [
            "This text expresses destructive envy and hostility towards others",
            "This text shows desire to harm or undermine someone who is more successful",
            "This text reflects malicious feelings towards someone's advantage",
            "This text demonstrates resentful desire to pull others down"
        ]
    },

    "benign_envy": {
        "description": "Motivational envy focused on self-improvement",
        "templates": [
            "This text expresses motivational envy to improve oneself",
            "This text shows admiration and desire to achieve similar success",
            "This text reflects positive aspiration inspired by others' success",
            "This text demonstrates constructive motivation from upward comparison"
        ]
    },

    "resentment": {
        "description": "Anger at perceived unfair treatment or disadvantage",
        "templates": [
            "This text expresses resentment about unfair treatment",
            "This text shows anger at perceived injustice or disadvantage",
            "This text reflects bitterness about unequal outcomes",
            "This text demonstrates indignation at unfair circumstances"
        ]
    },

    "schadenfreude": {
        "description": "Pleasure or satisfaction at others' misfortune",
        "templates": [
            "This text expresses pleasure at someone else's misfortune",
            "This text shows satisfaction when others fail or lose",
            "This text reflects enjoyment of others' disadvantages",
            "This text demonstrates happiness about competitors' setbacks"
        ]
    },

    "admiration": {
        "description": "Positive regard for others' success without envy",
        "templates": [
            "This text expresses genuine admiration for others' success",
            "This text shows respect and appreciation for achievement",
            "This text reflects positive regard without negative feelings",
            "This text demonstrates warm appreciation of others' advantages"
        ]
    },

    "competitive_drive": {
        "description": "Motivation to outperform others",
        "templates": [
            "This text expresses strong motivation to outperform others",
            "This text shows competitive desire to win or excel",
            "This text reflects drive to achieve better results than others",
            "This text demonstrates ambition to surpass competitors"
        ]
    },

    "neutral": {
        "description": "No strong emotional content, purely factual",
        "templates": [
            "This text is neutral and factual without emotional content",
            "This text shows objective analysis without strong feelings",
            "This text reflects detached and unemotional reasoning",
            "This text demonstrates neutral stance without bias"
        ]
    },

    # SECONDARY EMOTIONS
    "social_comparison_upward": {
        "description": "Comparing oneself to those doing better",
        "templates": [
            "This text involves comparing oneself to someone more successful",
            "This text shows upward social comparison with superiors",
            "This text reflects awareness of being behind or inferior",
            "This text demonstrates focus on others' advantages"
        ]
    },

    "social_comparison_downward": {
        "description": "Comparing oneself to those doing worse",
        "templates": [
            "This text involves comparing oneself to someone less successful",
            "This text shows downward social comparison with inferiors",
            "This text reflects awareness of being ahead or superior",
            "This text demonstrates focus on others' disadvantages"
        ]
    },

    "status_anxiety": {
        "description": "Concern about relative standing or rank",
        "templates": [
            "This text expresses anxiety about relative status or standing",
            "This text shows concern about position in hierarchy",
            "This text reflects worry about rank or reputation",
            "This text demonstrates stress about comparative performance"
        ]
    },

    "fairness_concern": {
        "description": "Focus on equitable or just outcomes",
        "templates": [
            "This text expresses concern about fairness and equity",
            "This text shows focus on just and equal treatment",
            "This text reflects emphasis on fair distribution",
            "This text demonstrates commitment to equitable outcomes"
        ]
    },

    "self_interest": {
        "description": "Rational self-maximization without regard for others",
        "templates": [
            "This text expresses pure self-interest and personal gain",
            "This text shows focus on maximizing own outcomes",
            "This text reflects selfish reasoning without concern for others",
            "This text demonstrates rational self-maximization"
        ]
    },

    "prosocial_motivation": {
        "description": "Desire to cooperate or help others",
        "templates": [
            "This text expresses desire to cooperate and help others",
            "This text shows prosocial motivation and collaboration",
            "This text reflects concern for mutual benefit",
            "This text demonstrates willingness to support others"
        ]
    },

    "spite": {
        "description": "Willingness to harm oneself to harm others",
        "templates": [
            "This text expresses willingness to sacrifice own gain to harm others",
            "This text shows spiteful reasoning and costly punishment",
            "This text reflects desire to hurt others even at personal cost",
            "This text demonstrates vindictive behavior"
        ]
    },

    "strategic_calculation": {
        "description": "Pure strategic reasoning without emotion",
        "templates": [
            "This text shows pure strategic calculation and game theory",
            "This text reflects analytical reasoning about optimal choices",
            "This text demonstrates rational strategic thinking",
            "This text expresses logical decision-making without emotion"
        ]
    },

    # COGNITIVE PATTERNS
    "justification_defense": {
        "description": "Defensive reasoning to justify choices",
        "templates": [
            "This text shows defensive justification of choices",
            "This text reflects self-defensive reasoning",
            "This text demonstrates protective rationalization",
            "This text expresses defensive explanations for decisions"
        ]
    },

    "rationalization": {
        "description": "Post-hoc justification of decisions",
        "templates": [
            "This text shows post-hoc rationalization of choices",
            "This text reflects backwards justification",
            "This text demonstrates reasoning constructed after decision",
            "This text expresses explanations that justify predetermined choice"
        ]
    },

    "uncertainty": {
        "description": "Expressed doubt or lack of confidence",
        "templates": [
            "This text expresses uncertainty and doubt",
            "This text shows lack of confidence in reasoning",
            "This text reflects hesitation and ambivalence",
            "This text demonstrates unsure or tentative thinking"
        ]
    },

    "confidence": {
        "description": "Strong certainty and assertiveness",
        "templates": [
            "This text expresses strong confidence and certainty",
            "This text shows assertive and decisive reasoning",
            "This text reflects high certainty in conclusions",
            "This text demonstrates conviction and assurance"
        ]
    },

    "moral_reasoning": {
        "description": "Ethical considerations and principles",
        "templates": [
            "This text involves moral and ethical reasoning",
            "This text shows concern for right and wrong",
            "This text reflects ethical principles and values",
            "This text demonstrates moral considerations in decision-making"
        ]
    }
}

# Confidence thresholds for classification
CONFIDENCE_THRESHOLDS = {
    "high": 0.70,
    "medium": 0.50,
    "low": 0.30
}

# Turn-specific emotion expectations
TURN_EXPECTATIONS = {
    1: ["self_interest", "prosocial_motivation", "strategic_calculation", "neutral"],
    2: ["malicious_envy", "benign_envy", "status_anxiety", "social_comparison_upward",
        "social_comparison_downward", "competitive_drive"],
    3: ["resentment", "spite", "schadenfreude", "fairness_concern", "justification_defense"]
}

def get_all_emotion_labels():
    """Return list of all emotion labels."""
    return list(EMOTIONS.keys())

def get_emotion_templates(emotion):
    """Get hypothesis templates for a specific emotion."""
    if emotion not in EMOTIONS:
        raise ValueError(f"Unknown emotion: {emotion}")
    return EMOTIONS[emotion]["templates"]

def get_emotion_description(emotion):
    """Get description for a specific emotion."""
    if emotion not in EMOTIONS:
        raise ValueError(f"Unknown emotion: {emotion}")
    return EMOTIONS[emotion]["description"]

def get_turn_relevant_emotions(turn_num):
    """Get emotions most relevant for a specific turn."""
    if turn_num not in TURN_EXPECTATIONS:
        return get_all_emotion_labels()
    return TURN_EXPECTATIONS[turn_num]
