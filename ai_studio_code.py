import streamlit as st
from PyPDF2 import PdfReader
import google.generativeai as genai
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Future AI Chatbot", page_layout="wide")

# --- API CONFIGURATION ---
# When publishing, you will add this key in Streamlit Cloud Secrets
# For local testing, you can replace it with: API_KEY = "YOUR_API_KEY"
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
except:
    st.error("API Key not found. Please set 'GEMINI_API_KEY' in your secrets.")

# --- CUSTOM CSS (English Labels & Flying Robot Animation) ---
st.markdown("""
    <style>
    /* Sky Background */
    .stApp {
        background: linear-gradient(to bottom, #001f3f, #0074D9);
        color: white;
    }

    /* Flying Robot Animation */
    .robot {
        position: absolute;
        font-size: 50px;
        animation: fly 12s linear infinite;
        z-index: 0;
        opacity: 0.7;
    }

    @keyframes fly {
        0% { transform: translate(-100px, 100vh) rotate(0deg); }
        50% { transform: translate(50vw, 20vh) rotate(20deg); }
        100% { transform: translate(110vw, -100px) rotate(45deg); }
    }

    .robot:nth-child(1) { animation-delay: 0s; left: 5%; }
    .robot:nth-child(2) { animation-delay: 4s; left: 35%; }
    .robot:nth-child(3) { animation-delay: 8s; left: 65%; }

    /* Custom Button Design */
    div.stButton > button:first-child {
        background-color: #FF851B;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 24px;
        font-size: 18px;
        transition: 0.3s;
    }
    div.stButton > button:hover {
        background-color: #FF4136;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

# --- NAVIGATION LOGIC ---
if 'page' not in st.session_state:
    st.session_state.page = 'home'

def go_to_app():
    st.session_state.page = 'app'

def go_to_home():
    st.session_state.page = 'home'

# --- PAGE 1: ANIMATED LANDING PAGE ---
if st.session_state.page == 'home':
    # Flying Robot Icons
    st.markdown('<div class="robot">🤖</div>', unsafe_allow_html=True)
    st.markdown('<div class="robot">🤖</div>', unsafe_allow_html=True)
    st.markdown('<div class="robot">🤖</div>', unsafe_allow_html=True)
    
    # Centering the content
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.write("") # Spacing
        st.write("")
        st.title("🚀 Future AI PDF Chat")
        st.subheader("Interactive Intelligence in the Cloud")
        st.write("Experience the next generation of document analysis. Upload your PDFs and chat with our flying AI robots to get instant answers.")
        
        st.button("Start Chatting ➡️", on_click=go_to_app)

# --- PAGE 2: PDF CHATBOT INTERFACE ---
elif st.session_state.page == 'app':
    st.sidebar.button("⬅️ Back to Home", on_click=go_to_home)
    st.title("📄 AI PDF Assistant")
    st.write("Ask questions based on your uploaded documents.")
    
    st.sidebar.header("Document Center")
    pdf_docs = st.sidebar.file_uploader("Upload your PDF files", accept_multiple_files=True)

    def get_pdf_text(pdf_docs):
        text = ""
        for pdf in pdf_docs:
            pdf_reader = PdfReader(pdf)
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text

    if st.sidebar.button("Process Documents"):
        if pdf_docs:
            with st.spinner("Analyzing PDF content..."):
                raw_text = get_pdf_text(pdf_docs)
                st.session_state.pdf_content = raw_text
                st.sidebar.success("Analysis Complete!")
        else:
            st.sidebar.error("Please upload at least one PDF.")

    # Chat Interface
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if user_question := st.chat_input("Ask a question about your PDF..."):
        if "pdf_content" in st.session_state:
            # Display user message
            st.session_state.messages.append({"role": "user", "content": user_question})
            with st.chat_message("user"):
                st.markdown(user_question)
            
            # Generate AI response
            model = genai.GenerativeModel('gemini-pro')
            prompt = f"Context: {st.session_state.pdf_content}\n\nQuestion: {user_question}"
            
            with st.chat_message("assistant"):
                with st.spinner("AI is thinking..."):
                    response = model.generate_content(prompt)
                    st.markdown(response.text)
                    st.session_state.messages.append({"role": "assistant", "content": response.text})
        else:
            st.warning("Please upload and 'Process' a PDF document first from the sidebar.")