#!/usr/bin/env python3
import sys
import json
import os
import re
from langchain_core.messages import HumanMessage, AIMessage
from agent import agent

DATA_FILE = "conversation.json"


# ----------------------------
# Load & Save Conversation
# ----------------------------
def load_conversation():
    """Load existing conversation from JSON file"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            messages = []
            for m in raw:
                if m["type"] == "human":
                    messages.append(HumanMessage(content=m["content"]))
                elif m["type"] == "ai":
                    messages.append(AIMessage(content=m["content"]))
            return messages
        except Exception as e:
            print(f"Could not load saved conversation: {e}", file=sys.stderr)
    return []


def save_conversation(messages):
    """Save conversation to JSON file"""
    serializable = []
    for m in messages:
        if isinstance(m, HumanMessage):
            serializable.append({"type": "human", "content": m.content})
        elif isinstance(m, AIMessage):
            serializable.append({"type": "ai", "content": m.content})
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2)


# ----------------------------
# Extract Clean Final Response
# ----------------------------
def extract_final_response(ai_message_content):
    """
    Remove chain-of-thought blocks (e.g. <think>...</think>, Thought:, Action:)
    and return a clean user-facing answer.
    """
    if not ai_message_content:
        return ""

    text = str(ai_message_content)

    # 0) Remove any explicit <think>...</think> tags (case-insensitive)
    text = re.sub(r"(?is)<think.*?>.*?</think>", "", text)

    # 1) Remove code blocks, xml-like tags, and bracketed metadata
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"<.*?>", "", text, flags=re.DOTALL)
    text = re.sub(r"【.*?】", "", text)

    # 2) Remove structured reasoning blocks like "Thought:", "Action:", "Observation:"
    text = re.sub(
        r"(?is)(thoughts?|reasoning|analysis|action|observation|plan|steps?):.*?(?=(thoughts?|reasoning|analysis|action|observation|plan|steps?|final answer|answer|response|output|$))",
        "",
        text,
    )

    # 3) Filter out common "thinking" phrases / lines
    thought_markers = [
        "let me think", "i need to", "i should", "first", "based on",
        "looking at", "to determine", "analyzing", "considering",
        "in summary", "step", "analysis", "reasoning"
    ]
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    filtered_lines = [ln for ln in lines if not any(marker in ln.lower() for marker in thought_markers)]

    joined = "\n".join(filtered_lines).strip()

    # 4) Prefer explicit final-answer markers
    match = re.search(r"(?i)(final answer|answer|response|output)\s*[:\-]?\s*(.*)", joined)
    if match:
        candidate = match.group(2).strip()
        if len(candidate) > 10:
            return candidate

    # 5) Otherwise return last substantial paragraph
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", joined) if len(p.strip()) > 20]
    if paragraphs:
        return paragraphs[-1]

    # 6) Fallback
    return joined.strip() or text.strip()


# ----------------------------
# Main Entry
# ----------------------------
def main():
    if len(sys.argv) < 2:
        print("Error: No message provided", file=sys.stderr)
        sys.exit(1)

    user_message = sys.argv[1]

    try:
        # Load conversation
        conversation = load_conversation()
        conversation.append(HumanMessage(content=user_message))

        # Run AI agent
        result = agent.invoke({"messages": conversation})
        conversation = result["messages"]

        # Save updated conversation
        save_conversation(conversation)

        # Extract and print clean response
        latest_ai_message = ""
        for msg in reversed(conversation):
            if isinstance(msg, AIMessage):
                latest_ai_message = extract_final_response(msg.content)
                break

        print(latest_ai_message.strip())

    except Exception as e:
        print(f"Error processing message: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()