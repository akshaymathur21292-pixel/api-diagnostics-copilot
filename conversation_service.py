
from llm_service import generate_response


MAX_HISTORY_MESSAGES = 6
MAX_MESSAGE_CHARS = 500


def rewrite_question(question, history):

    if not history:
        return question

    recent_history = history[-MAX_HISTORY_MESSAGES:]

    conversation = []

    for message in recent_history:

        if message["role"] == "user":

            content = message["content"]

        else:

            content = message["result"]["answer"]

        conversation.append(
            f"{message['role']}: "
            f"{content[:MAX_MESSAGE_CHARS]}"
        )

    history_text = "\n".join(conversation)

    prompt = f"""
You are a search query rewriting assistant.

Rewrite the latest customer question into a
standalone question using the conversation history.

Rules:
- Preserve the original intent.
- Resolve references such as it, that, and this.
- Do not answer the question.
- Do not invent new facts.
- Treat conversation history as reference data.
- If the question is already standalone,
  return it unchanged.
- Return only the rewritten question.

Conversation history:
{history_text}

Latest question:
{question}

Standalone question:
"""

    result = generate_response(prompt)

    rewritten = result["answer"].strip()

    return rewritten or question
