
FRAMEWORKS = {
    "Builder's journey": (
        "Problem → motivation → experiment → "
        "named solution → learning."
    ),

    "Personal journey": (
        "Situation → struggle → turning point → "
        "growth → reflection."
    ),

    "Technical insight": (
        "Observation → technical explanation → "
        "concrete example → implication."
    ),

    "Product launch": (
        "Pain point → introduce product by name → "
        "differentiation → value → appropriate CTA."
    ),

    "Discovery": (
        "Question → unexpected finding → "
        "evidence → significance."
    ),

    "Thought leadership": (
        "Perspective → argument → evidence → "
        "implication → discussion."
    ),

    "Educational": (
        "Question → concept → example → "
        "practical takeaway."
    ),

    "Comedy": (
        "Relatable setup → tension → "
        "unexpected contrast → payoff."
    ),

    "Community story": (
        "Motivation → contribution → "
        "impact → invitation."
    ),

    "News and insights": (
        "Event → context → significance → "
        "remaining uncertainty."
    ),
}


INTENT_GUIDANCE = {
    "Auto-detect": (
        "Infer the most appropriate communication "
        "goal from the source and creator context."
    ),

    "Product launch": (
        "Introduce the named product early. Explain "
        "the problem, differentiation and value."
    ),

    "Build in public": (
        "Highlight the development journey, decisions, "
        "tradeoffs and learning. Use only supplied "
        "personal experiences."
    ),

    "Personal journey": (
        "Organize the creator's actual experiences "
        "into an authentic emotional progression."
    ),

    "Knowledge sharing": (
        "Identify one useful insight and explain "
        "why the audience should care."
    ),

    "Thought leadership": (
        "Express the creator's supplied viewpoint "
        "with supporting reasoning and evidence."
    ),

    "Product review": (
        "Explain supported capabilities and limitations. "
        "Do not invent hands-on usage."
    ),

    "Awareness": (
        "Explain the issue, its relevance and "
        "a meaningful takeaway."
    ),
}


PERSPECTIVE_GUIDANCE = {
    "Auto / Neutral": (
        "Use neutral narration unless the creator "
        "explicitly provides a personal perspective."
    ),

    "Creator / Founder": (
        "The user identifies as the creator. "
        "First-person ownership is permitted, "
        "but do not invent motivations or achievements."
    ),

    "Reader / Learner": (
        "Write from a reader's perspective. "
        "Do not imply authorship of the source."
    ),

    "Independent reviewer": (
        "Maintain independent commentary. "
        "Do not invent personal product usage."
    ),

    "Educator": (
        "Explain the subject clearly without "
        "inventing teaching credentials."
    ),

    "Personal experience": (
        "Use the user's supplied experiences. "
        "Never fabricate personal events."
    ),
}
