import streamlit as st
from google import genai

st.set_page_config(page_title="AI WhatsApp & Notice Organizer", page_icon="📌", layout="wide")
st.title("📌 AI WhatsApp & Study Group Notice Organizer")
st.write("Turn messy WhatsApp group chats or long college announcements into clean deadlines, exam dates, and action items.")

api_key = st.sidebar.text_input("Enter your Gemini API Key:", type="password")
st.sidebar.markdown("---")
st.sidebar.info("💡 **Tip:** On WhatsApp, open any group → Menu (⋮) → More → Export chat → Without media, then upload the `.txt` file here!")

tab1, tab2 = st.tabs(["📂 Upload WhatsApp Export (.txt)", "📋 Paste Messy Messages"])

raw_text = ""

with tab1:
    uploaded_file = st.file_uploader("Upload exported WhatsApp chat (.txt)", type=["txt"])
    if uploaded_file:
        content = uploaded_file.read().decode("utf-8", errors="ignore")
        raw_text = content[-20000:]
        st.success(f"Loaded chat file ({len(content)} characters). Ready to organize!")

with tab2:
    pasted_text = st.text_area("Paste long WhatsApp forwards or notices here:", height=200, placeholder="Paste messages here...")
    if pasted_text:
        raw_text = pasted_text

if st.button("✨ Organize Notices & Deadlines", type="primary"):
    if not api_key:
        st.error("Please enter your Gemini API Key in the left sidebar first.")
    elif not raw_text.strip():
        st.warning("Please upload a chat file or paste some text first.")
    else:
        with st.spinner("Extracting deadlines, links, and tasks..."):
            try:
                client = genai.Client(api_key=api_key)
                prompt = f"""
                You are a smart assistant for engineering students and working teams. 
                Analyze the following messy chat messages/announcements and extract ONLY useful information.
                Ignore casual chit-chat like 'good morning', 'ok', or 'thanks'.

                Organize the output cleanly into these exact sections using Markdown:
                ### 🗓️ Upcoming Deadlines & Exam Dates
                (Create a Markdown table with columns: Date/Time | Event/Submission | Details)

                ### ✅ Action Items / Tasks to Complete
                (Bulleted checklist of things the user needs to do)

                ### 🔗 Important Links & Resources Shared
                (List any URLs, Google Forms, or Drive links with a short description of what each link is for)

                ### 📢 General Announcements
                (Any other important rules, room changes, or notices)

                Messages to analyze:
                {raw_text}
                """
                response = client.models.generate_content(
                    model="gemini-3.1-flash-lite",
                    contents=prompt
                )
                st.markdown("---")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Error: {e}")
