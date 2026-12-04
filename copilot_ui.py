import streamlit as st
import requests
import asyncio

from agent_service import run_agent
from rag_service import RAGService
from conversation_service import rewrite_question


@st.cache_resource
def get_rag_service():

    return RAGService()


def render_assistant_response(result):

    st.markdown(result["answer"])

    if "execution_history" in result:

        with st.expander("Tool execution history"):

            history = result["execution_history"]

            if not history:
                st.info("No tools were executed.")

            for index, entry in enumerate(
                history, start=1
            ):

                st.markdown(
                    f"**{index}. {entry['tool']}**"
                )

                st.caption("Input arguments")
                st.json(entry["arguments"])

                st.caption("Tool response")
                st.json(entry["result"])

                st.divider()

    if "rewritten_question" in result:

        with st.expander("Query diagnostics"):

            st.write("Original question:")

            st.code(
                result["original_question"],
                language=None
            )

            st.write("Rewritten question:")

            st.code(
                result["rewritten_question"],
                language=None
            )

    sources = result.get("sources", [])

    if sources:

        with st.expander("Retrieved sources"):

            for source in sources:

                st.markdown(
                    f"**[Source {source['reference']}] "
                    f"{source['document']}**"
                )

                st.write(source["heading"])

                st.caption(
                    f"Similarity score: {source['score']}"
                )

    if "latency_seconds" in result or "execution_history" in result:

        with st.expander("Inference metrics"):

            col1, col2, col3 = st.columns(3)

            latency = result.get("latency_seconds")

            col1.metric(
                "Latency",
                f"{latency} s" if latency is not None else "N/A"
            )

            if "execution_history" in result:

                col2.metric(
                    "Tool calls",
                    len(result["execution_history"])
                )

                col3.metric(
                    "Iterations",
                    result.get("iterations", "N/A")
                )

            else:

                col2.metric(
                    "Input tokens",
                    result.get("input_tokens", "N/A")
                )

                col3.metric(
                    "Output tokens",
                    result.get("output_tokens", "N/A")
                )

                st.caption(
                    f"Model: {result.get('model', 'Unknown')}"
                )

                st.caption(
                    "Transaction diagnostics used: "
                    f"{result.get('diagnostics_used', False)}"
                )


def render_copilot():

    st.header("API Diagnostics Copilot")

    st.caption(
        "Ask questions about API integrations, "
        "payments and webhook delivery."
    )

    mode = st.radio(
        "Investigation mode",
        ["Traditional RAG", "AI Agent (MCP)"],
        index=1,
        horizontal=True
    )

    payment_id = ""

    if mode == "Traditional RAG":

        payment_id = st.text_input(
            "Payment ID (optional)",
            key="copilot_payment_id"
        ).strip()

    if "copilot_messages" not in st.session_state:

        st.session_state.copilot_messages = []

    if st.button("Clear conversation"):

        st.session_state.copilot_messages = []

    for message in st.session_state.copilot_messages:

        with st.chat_message(message["role"]):

            if message["role"] == "user":

                st.markdown(message["content"])

            else:

                render_assistant_response(
                    message["result"]
                )

    question = st.chat_input(
        "Ask about your API integration"
    )

    if question:

        history = list(
            st.session_state.copilot_messages
        )

        st.session_state.copilot_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Investigating your question..."
                ):

                    if mode == "AI Agent (MCP)":

                        result = asyncio.run(
                            run_agent(
                                question,
                                history=history
                            )
                        )

                    else:

                        rag = get_rag_service()

                        rewritten_question = rewrite_question(
                            question,
                            history
                        )

                        result = rag.ask(
                            rewritten_question,
                            payment_id=payment_id or None
                        )

                        result["original_question"] = question

                        result["rewritten_question"] = rewritten_question

                render_assistant_response(result)

                st.session_state.copilot_messages.append({
                    "role": "assistant",
                    "result": result
                })

            except requests.HTTPError as error:

                status = error.response.status_code

                if status == 404:

                    st.error(
                        "A required resource was not found. "
                        "Check the payment ID or Ollama model."
                    )

                elif status in (401, 403):

                    st.error(
                        "Access denied. Check your credentials."
                    )

                else:

                    st.error(
                        f"Request failed: HTTP {status}"
                    )

            except requests.RequestException:

                st.error(
                    "Unable to communicate with a required "
                    "service. Check FastAPI and Ollama."
                )

            except Exception:

                st.error(
                    "An unexpected error occurred."
                )