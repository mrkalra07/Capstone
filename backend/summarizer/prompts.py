SUMMARY_PROMPTS = {
    "short": "Create a crisp short summary in 4-6 sentences. Preserve the main conclusion and the highest-value facts.",
    "medium": "Create a medium summary with concise paragraphs and 6-10 bullet highlights. Include important context and decisions.",
    "detailed": "Create a detailed executive summary with sections for overview, key points, implications, risks, and next steps.",
}


def chunk_prompt(text: str, language: str) -> str:
    return f"""
You are summarizing one chunk of a larger document.
Language: {language}

Return:
- concise summary
- key points
- any decisions, metrics, dates, or named entities

Chunk:
{text}
""".strip()


def reduce_prompt(partial_summaries: list[str], summary_type: str, language: str) -> str:
    instruction = SUMMARY_PROMPTS.get(summary_type, SUMMARY_PROMPTS["medium"])
    joined = "\n\n---\n\n".join(partial_summaries)
    return f"""
You are generating the final document summary from chunk-level summaries.
Language: {language}
Summary style: {summary_type}
Instruction: {instruction}

Also return:
1. A concise summary
2. Key points
3. Executive summary
4. Bullet highlights

Chunk summaries:
{joined}
""".strip()
