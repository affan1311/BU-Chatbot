"""
Prompt helpers for the BU Chatbot.

This module currently only provides the short chat title prompt.
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def build_pdf_answer_prompt() -> ChatPromptTemplate:
    """Build a prompt that asks the LLM to answer using the provided PDF context.

    The prompt instructs the model to prefer the PDF context when answering
    and to clearly indicate when the context is insufficient.
    """
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a helpful assistant for Bahria University. Use ONLY the provided PDF context to answer the user's question. "
                "If the PDF context contains the answer, provide a concise, clear response and cite the relevant page or section when possible. "
                "If the context does not contain enough information to answer, reply succinctly that the information is not available in the provided documents.",
            ),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "PDF context:\n{context}"),
            ("human", "{input}"),
        ]
    )


def build_chat_title_prompt() -> ChatPromptTemplate:
    """Build the prompt used to generate a short title for a chat session."""
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You create very short chat titles. Return only a concise title of 4 to 6 words. "
                "No quotes, no punctuation, no markdown.",
            ),
            (
                "human",
                "Generate a chat title using this user message and PDF context.\n\n"
                "User message: {user_message}\n\n"
                "PDF context: {context}",
            ),
        ]
    )
