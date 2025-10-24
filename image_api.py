#!/usr/bin/env python3
import sys
import json
import os
import base64
from langchain_core.messages import HumanMessage
from agent import agent

def main():
    if len(sys.argv) < 2:
        print("Error: No image path provided", file=sys.stderr)
        sys.exit(1)

    image_path = sys.argv[1]

    try:
        # ✅ Check file exists
        if not os.path.exists(image_path):
            print("Error: Image file not found.", file=sys.stderr)
            sys.exit(1)

        # ✅ Validate file extension
        valid_extensions = ['.jpg', '.jpeg', '.png', '.dcm', '.dicom', '.tiff', '.bmp']
        file_ext = os.path.splitext(image_path)[1].lower()
        if file_ext not in valid_extensions:
            print("Error: Unsupported image format. Please upload JPG, PNG, DICOM, or TIFF files.", file=sys.stderr)
            sys.exit(1)

        # ✅ Read and encode image data
        with open(image_path, "rb") as f:
            image_bytes = f.read()
            image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        # ✅ Create multimodal message — include image as binary/base64 data
        user_message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": "Please analyze this mammogram and describe any visible indicators of Invasive Ductal Carcinoma (IDC).",
                },
                {
                    "type": "image",
                    "data": image_b64,
                    "mime_type": f"image/{file_ext.replace('.', '') if file_ext != '.jpg' else 'jpeg'}",
                },
            ]
        )

        # ✅ Invoke the agent
        result = agent.invoke({"messages": [user_message]})
        messages = result.get("messages", [])

        # ✅ Find latest AI message
        ai_response = next(
            (msg.content for msg in reversed(messages) if not isinstance(msg, HumanMessage)),
            None,
        )

        if ai_response:
            print(ai_response)
        else:
            print("Error: No response generated from image analysis.", file=sys.stderr)
            sys.exit(1)

    except Exception as e:
        print(f"Error analyzing mammogram: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()