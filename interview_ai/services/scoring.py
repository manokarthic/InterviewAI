import re
from collections import Counter


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "how", "i", "in", "is", "it", "of", "on", "or", "that", "the", "their", "this",
    "to", "was", "what", "when", "which", "with", "you", "your",
}


def _tokens(text):
    return [word for word in re.findall(r"[a-z0-9+#.-]+", (text or "").lower()) if word not in STOP_WORDS]


def score_answer(answer, question):
    """Return transparent, heuristic practice scores; these are not an AI judgment."""
    answer_tokens = _tokens(answer)
    expected_tokens = _tokens(question.expected_answer)
    keyword_tokens = _tokens((question.keywords or "").replace("|", " "))
    answer_set = set(answer_tokens)

    expected_overlap = len(answer_set & set(expected_tokens)) / max(len(set(expected_tokens)), 1)
    keyword_overlap = len(answer_set & set(keyword_tokens)) / max(len(set(keyword_tokens)), 1)
    relevance = round(min(100, 100 * len(answer_set & set(expected_tokens)) / max(min(len(answer_set), 8), 1))) if answer_tokens else 0
    completeness = round(expected_overlap * 100)
    keyword_score = round(keyword_overlap * 100)

    words = len(answer_tokens)
    sentences = max(1, len(re.findall(r"[.!?]+", (answer or "").strip())))
    if words < 5:
        clarity = min(35, words * 7)
    elif words > 180:
        clarity = max(55, 100 - (words - 180) // 4)
    else:
        average_sentence = words / sentences
        clarity = 100 if 8 <= average_sentence <= 30 else max(65, 100 - int(abs(average_sentence - 19) * 1.8))

    overall = round((relevance * 0.30) + (completeness * 0.35) + (keyword_score * 0.20) + (clarity * 0.15), 1)
    matched = sorted(answer_set & set(keyword_tokens))
    if not answer_tokens:
        feedback = "Add an answer in your own words, then support it with a concise example."
    elif completeness < 40:
        feedback = "Try covering more of the key ideas in the reference notes and explain how they connect."
    elif clarity < 70:
        feedback = "Consider organizing your response into a few concise points and adding a concrete example."
    else:
        feedback = "Good practice response. Keep supporting your main points with specific examples."
    if matched:
        feedback += " Key concepts mentioned: " + ", ".join(matched[:5]) + "."

    return {
        "relevance_score": relevance,
        "completeness_score": completeness,
        "keyword_score": keyword_score,
        "clarity_score": clarity,
        "overall_score": overall,
        "feedback": feedback,
    }


def summarize_answers(answers):
    """Build an explanatory summary from saved heuristic answer scores."""
    if not answers:
        return {
            "overall_score": 0.0,
            "strengths": "No answers were submitted in this practice session.",
            "weaknesses": "No response data is available to review.",
            "recommendations": "Try another session and answer each question in your own words.",
        }

    score_fields = ("relevance_score", "completeness_score", "keyword_score", "clarity_score")
    per_answer = []
    for answer in answers:
        values = [getattr(answer, field) or 0 for field in score_fields]
        per_answer.append((answer, sum(values) / len(values)))
    overall = round(sum(value for _, value in per_answer) / len(per_answer), 1)
    strongest = max(per_answer, key=lambda item: item[1])[0]
    weakest = min(per_answer, key=lambda item: item[1])[0]
    return {
        "overall_score": overall,
        "strengths": f"Your strongest response was: {strongest.question.question_text}",
        "weaknesses": f"Consider revisiting: {weakest.question.question_text}",
        "recommendations": "Use a clear structure, include relevant key concepts, and give a specific example. Scores are heuristic learning signals, not factual correctness guarantees.",
    }
