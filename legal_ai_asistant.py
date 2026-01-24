import os
import time
from groq import Groq
import gradio as gr
import fitz
from PIL import Image
import pytesseract
from fpdf import FPDF

# Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Configure Groq API
os.environ['GROQ_API_KEY'] = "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"
client = Groq(api_key=os.environ['GROQ_API_KEY'])

conversation_history = []

# ------------------------- File Text Extraction ------------------------- #
def extract_text_from_file(uploaded_file):
    text = ""
    try:
        # Handle file path or file-like object
        filename = getattr(uploaded_file, 'name', uploaded_file)

        if filename.lower().endswith(".pdf"):
            doc = fitz.open(stream=uploaded_file.read() if hasattr(uploaded_file, 'read') else open(filename, "rb"), filetype="pdf")
            for page in doc:
                text += page.get_text()
        elif filename.lower().endswith((".png", ".jpg", ".jpeg")):
            image = Image.open(uploaded_file if hasattr(uploaded_file, 'read') else filename)
            text = pytesseract.image_to_string(image)
        else:
            text = "Unsupported file format. Please upload a PDF or image."
    except Exception as e:
        text = f"Error extracting text: {str(e)}"
    return text

# ------------------------- Chatbot Logic ------------------------- #
def legal_chatbot(user_query, uploaded_file):
    if not user_query and not uploaded_file:
        return "⚠️ Please enter a question or upload a case file."

    role_context = (
        "You are a seasoned Pakistani legal expert with over 30 years of experience. "
        "You know the Pakistan Penal Code, CrPC, CPC, and Evidence Act. "
        "Give lawful, clear, and practical advice."
    )

    if uploaded_file:
        file_text = extract_text_from_file(uploaded_file)
        user_query = f"{user_query}\n\nRefer to the following case details:\n{file_text}"

    messages = [
        {"role": "system", "content": role_context},
        {"role": "user", "content": user_query},
    ]

    conversation_history.append({"role": "user", "content": user_query})

    try:
        response = client.chat.completions.create(
            model="moonshotai/kimi-k2-instruct-0905",
            messages=messages,
        )
        reply = response.choices[0].message.content.strip()
        conversation_history.append({"role": "assistant", "content": reply})
        return reply
    except Exception as e:
        print(f"Groq API Error: {e}")
        return f"Error generating response: {str(e)}"

# ------------------------- Save Conversation ------------------------- #
def save_conversation():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for message in conversation_history:
        role = "You" if message["role"] == "user" else "Legal AI Assistant"
        pdf.multi_cell(0, 10, f"{role}: {message['content']}\n\n")
    pdf_file = f"conversation_{int(time.time())}.pdf"
    pdf.output(pdf_file)
    return pdf_file

# ------------------------- Clear Chat ------------------------- #
def clear_chat():
    global conversation_history
    conversation_history = []
    return "", gr.File.update(visible=False)

# ------------------------- Gradio Interface ------------------------- #
def gradio_interface():
    with gr.Blocks(title="Legal AI Assistant") as demo:
        gr.Markdown("## ⚖ Legal AI Assistant Chatbot")
        gr.Markdown("Ask any question related to Pakistani law or upload a case file.")

        with gr.Row():
            uploaded_file = gr.File(label="Upload PDF or Image")
            user_query = gr.Textbox(label="Enter your legal query here", lines=2)

        chat_output = gr.Markdown(label="Response")
        save_file_output = gr.File(label="Download Conversation PDF", visible=False)

        with gr.Row():
            generate_button = gr.Button("Get Legal Advice", variant="primary")
            clear_button = gr.Button("Start New")
            save_button = gr.Button("Save Conversation")

        # Callbacks
        generate_button.click(legal_chatbot, [user_query, uploaded_file], chat_output)
        clear_button.click(clear_chat, None, [chat_output, save_file_output])

        def on_save():
            pdf_file = save_conversation()
            return gr.File.update(value=pdf_file, visible=True)

        save_button.click(on_save, None, save_file_output)

    demo.launch(share=True)

gradio_interface()
