#!/usr/bin/env python3
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
import json
import base64
import re
import traceback
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from agent import agent

# Optional: For DICOM (.dcm) images
try:
    import pydicom
    from PIL import Image
    import numpy as np
except ImportError:
    pydicom = None
    Image = None
    np = None

app = Flask(__name__)
CORS(app)

DATA_FILE = "conversation.json"

# --------------------------------------------------
# Utility: Conversation Management
# --------------------------------------------------

def load_conversation():
    """Load previous conversation from file."""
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
                elif m["type"] == "tool":
                    messages.append(ToolMessage(content=m["content"], tool_call_id=m.get("tool_call_id", "")))
                else:
                    messages.append(AIMessage(content=m["content"]))
            return messages
        except Exception as e:
            print(f"Could not load conversation: {e}")
    return []


def save_conversation(messages):
    """Save updated conversation."""
    serializable = []
    for m in messages:
        if isinstance(m, HumanMessage):
            serializable.append({"type": "human", "content": m.content})
        elif isinstance(m, AIMessage):
            serializable.append({"type": "ai", "content": m.content})
        elif isinstance(m, ToolMessage):
            serializable.append({"type": "tool", "content": m.content, "tool_call_id": getattr(m, "tool_call_id", "")})
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2)

# --------------------------------------------------
# Utility: Filter Out Internal Thoughts
# --------------------------------------------------

def extract_final_response(content: str) -> str:
    """Remove AI internal thoughts or reasoning from response."""
    if not content:
        return ""

    # Remove thought-style sections
    text = re.sub(
        r"(?is)(thought|reasoning|analysis|plan|step|observation)\s*[:\-].*?(?=(thought|reasoning|analysis|plan|observation|final answer|response|assistant|$))",
        "",
        content,
    )

    # Remove code blocks
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)

    # Filter lines that sound like thinking
    bad_markers = [
        "let me think", "i need to", "i should", "based on", "looking at",
        "first,", "to determine", "i'll analyze", "considering"
    ]
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    clean_lines = [ln for ln in lines if not any(marker in ln.lower() for marker in bad_markers)]

    # Prefer "Final Answer:" or "Response:" cues
    joined = "\n".join(clean_lines)
    match = re.search(r"(?i)(final answer|response|assistant|output)\s*[:\-]?\s*(.*)", joined)
    if match:
        return match.group(2).strip()

    # Otherwise, last meaningful paragraph
    paragraphs = [p.strip() for p in joined.split("\n\n") if len(p.strip()) > 30]
    if paragraphs:
        return paragraphs[-1]
    return joined.strip()

# --------------------------------------------------
# Helper: Convert DICOM to PNG if needed
# --------------------------------------------------

def convert_dicom_to_png(dicom_path):
    """Convert .dcm to PNG (used for mammogram images)."""
    if not pydicom or not Image:
        raise ImportError("pydicom and Pillow are required for DICOM conversion.")

    dcm = pydicom.dcmread(dicom_path)
    pixel_array = dcm.pixel_array

    # Normalize pixel data
    pixel_array = (pixel_array - pixel_array.min()) / (pixel_array.max() - pixel_array.min()) * 255
    image = Image.fromarray(pixel_array.astype(np.uint8))

    # Save to temp PNG file
    png_path = tempfile.NamedTemporaryFile(delete=False, suffix=".png").name
    image.save(png_path)
    return png_path

# --------------------------------------------------
# Routes
# --------------------------------------------------

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle normal text chat messages."""
    try:
        data = request.json
        user_message = data.get('message', '')

        conversation = load_conversation()
        conversation.append(HumanMessage(content=user_message))

        result = agent.invoke({"messages": conversation})
        conversation = result["messages"]

        save_conversation(conversation)

        # Extract clean AI response
        latest_ai_message = ""
        for msg in reversed(conversation):
            if isinstance(msg, AIMessage):
                latest_ai_message = extract_final_response(msg.content)
                break

        return jsonify({
            "success": True,
            "response": latest_ai_message
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    """Handle mammogram (image) uploads."""
    try:
        data = request.json
        image_data = data.get('image', '')

        if not image_data or ',' not in image_data:
            return jsonify({"success": False, "error": "Invalid image data"}), 400

        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1])

        # Save temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
            tmp.write(image_bytes)
            tmp_path = tmp.name

        # Convert DICOM to PNG if needed
        if tmp_path.lower().endswith(".dcm"):
            tmp_path = convert_dicom_to_png(tmp_path)

        # Prepare multimodal message
        conversation = load_conversation()
        message = HumanMessage(content=[
            {
                "type": "text",
                "text": (
                    "Please analyze this mammogram image and describe any visible signs of "
                    "Invasive Ductal Carcinoma (IDC). Provide educational insight, not diagnosis."
                )
            },
            {
                "type": "image",
                "data": base64.b64encode(open(tmp_path, "rb").read()).decode("utf-8"),
                "mime_type": "image/png"
            }
        ])
        conversation.append(message)

        # Run agent
        result = agent.invoke({"messages": conversation})
        conversation = result["messages"]
        save_conversation(conversation)

        os.unlink(tmp_path)

        # Extract AI response
        latest_ai_message = ""
        for msg in reversed(conversation):
            if isinstance(msg, AIMessage):
                latest_ai_message = extract_final_response(msg.content)
                break

        return jsonify({
            "success": True,
            "response": latest_ai_message or "No analysis result generated."
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Image analysis failed: {str(e)}"}), 500


@app.route('/api/conversation', methods=['GET'])
def get_conversation():
    """Return entire conversation history."""
    try:
        conversation = load_conversation()
        messages = []
        for msg in conversation:
            if isinstance(msg, HumanMessage):
                messages.append({"type": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                messages.append({"type": "ai", "content": extract_final_response(msg.content)})
        return jsonify({"success": True, "messages": messages})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/clear-conversation', methods=['POST'])
def clear_conversation():
    """Reset chat history."""
    try:
        if os.path.exists(DATA_FILE):
            os.remove(DATA_FILE)
        return jsonify({"success": True, "message": "Conversation cleared"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# --------------------------------------------------
# Main
# --------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True, port=5000)
