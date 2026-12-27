from navigation import show_navigation

import streamlit as st
from streamlit_mic_recorder import speech_to_text
from common_style import apply_common_style

st.set_page_config(
    page_title="Kannada Voice Assistance",
    page_icon="🎤",
    layout="centered"
)

apply_common_style()

st.title("🎤 Kannada Voice Assistance")
st.write("Speak in Kannada or English to get house tax guidance.")

st.info(
    "Click the microphone, speak your question, "
    "and view the assistant's response."
)

language = st.selectbox(
    "Select your language",
    ["Kannada", "English"]
)

if language == "Kannada":
    st.subheader("ಕನ್ನಡ ಧ್ವನಿ ಸಹಾಯ")
    st.write("ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಕನ್ನಡದಲ್ಲಿ ಕೇಳಿ.")

    spoken_text = speech_to_text(
        language="kn",
        start_prompt="🎤 ಮಾತನಾಡಲು ಪ್ರಾರಂಭಿಸಿ",
        stop_prompt="⏹️ ನಿಲ್ಲಿಸಿ",
        just_once=True,
        use_container_width=True,
        key="kannada_voice"
    )

else:
    st.subheader("English Voice Assistance")
    st.write("Ask your house tax question in English.")

    spoken_text = speech_to_text(
        language="en",
        start_prompt="🎤 Start Speaking",
        stop_prompt="⏹️ Stop",
        just_once=True,
        use_container_width=True,
        key="english_voice"
    )

def get_response(question, selected_language):

    q = question.lower()

    if selected_language == "Kannada":

        if any(word in q for word in ["ತೆರಿಗೆ", "ಹೌಸ್ ಟ್ಯಾಕ್ಸ್"]):
            return "ಮನೆಯ ತೆರಿಗೆ ವಿವರಗಳನ್ನು ತಿಳಿಯಲು House Tax Details ಪುಟವನ್ನು ತೆರೆಯಿರಿ."

        elif any(word in q for word in ["ಪಾವತಿ", "ಹಣ"]):
            return "ತೆರಿಗೆ ಪಾವತಿಸಲು EasyPay ಪುಟವನ್ನು ತೆರೆಯಿರಿ."

        elif any(word in q for word in ["ಆಸ್ತಿ", "ಪಿಐಡಿ"]):
            return "ನಿಮ್ಮ ಆಸ್ತಿಯನ್ನು ನೋಂದಾಯಿಸಲು Property Registration ಪುಟವನ್ನು ತೆರೆಯಿರಿ."

        elif any(word in q for word in ["ಜ್ಞಾಪನೆ", "ವಾಟ್ಸಾಪ್"]):
            return "ತೆರಿಗೆ ಜ್ಞಾಪನೆಗಾಗಿ WhatsApp Reminders ಪುಟವನ್ನು ತೆರೆಯಿರಿ."

        else:
            return "ದಯವಿಟ್ಟು ಮನೆ ತೆರಿಗೆ, ಪಾವತಿ ಅಥವಾ ಆಸ್ತಿ ನೋಂದಣಿ ಬಗ್ಗೆ ಕೇಳಿ."

    else:

        if any(word in q for word in ["tax", "house tax"]):
            return "Open House Tax Details to view your property tax information."

        elif any(word in q for word in ["payment", "pay"]):
            return "Open EasyPay to view the guided payment instructions."

        elif any(word in q for word in ["property", "pid"]):
            return "Open Property Registration to register your property."

        elif any(word in q for word in ["reminder", "whatsapp"]):
            return "Open WhatsApp Reminders to prepare a tax reminder."

        else:
            return "Please ask about house tax, payment, property registration or reminders."

if spoken_text:

    st.subheader("Your Question")
    st.write(spoken_text)

    answer = get_response(spoken_text, language)

    st.subheader("Assistant Response")
    st.success(answer)

    if language == "Kannada":
        st.caption("ಇದು ಮೂಲಭೂತ ಧ್ವನಿ ಸಹಾಯದ ಡೆಮೊ ಆಗಿದೆ.")

    else:
        st.caption("This is a basic voice assistance demo.")

st.divider()

st.subheader("Try These Questions")

if language == "Kannada":
    st.write("1. ಮನೆ ತೆರಿಗೆ ವಿವರಗಳನ್ನು ಹೇಗೆ ನೋಡುವುದು?")
    st.write("2. ತೆರಿಗೆಯನ್ನು ಹೇಗೆ ಪಾವತಿಸುವುದು?")
    st.write("3. ಆಸ್ತಿಯನ್ನು ಹೇಗೆ ನೋಂದಾಯಿಸುವುದು?")

else:
    st.write("1. How can I view my house tax?")
    st.write("2. How can I pay my house tax?")
    st.write("3. How can I register my property?")

# COMMON PAGE NAVIGATION
show_navigation("pages/9_Kannada_Voice_Assistance.py")
