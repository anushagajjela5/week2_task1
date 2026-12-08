
import tkinter as tk
from tkinter import scrolledtext
import json
import random
import re
from datetime import datetime
from difflib import SequenceMatcher


# ==========================================
# LOAD INTENT DATASET
# ==========================================

with open("intents.json", "r", encoding="utf-8") as file:
    data = json.load(file)

intents = data["intents"]

conversation_history = []
last_intent = None


# ==========================================
# TEXT PREPROCESSING
# ==========================================

def preprocess(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    return text.split()


# ==========================================
# INTENT RECOGNITION
# ==========================================

def identify_intent(user_input):

    message = " ".join(preprocess(user_input))

    best_intent = None
    best_score = 0

    for intent in intents:

        for pattern in intent["patterns"]:

            pattern_text = " ".join(preprocess(pattern))

            # Exact or partial phrase matching
            if pattern_text in message:
                score = 1.0

            else:
                user_words = set(message.split())
                pattern_words = set(pattern_text.split())

                if not pattern_words:
                    continue

                # Word overlap score
                overlap = len(user_words & pattern_words)
                score = overlap / len(pattern_words)

                # Similarity for slightly different wording
                similarity = SequenceMatcher(
                    None, message, pattern_text
                ).ratio()

                score = max(score, similarity * 0.8)

            if score > best_score:
                best_score = score
                best_intent = intent["tag"]

    # Minimum confidence threshold
    if best_score >= 0.45:
        return best_intent

    return None


# ==========================================
# RESPONSE GENERATION
# ==========================================

def get_response(user_input):

    global last_intent

    message = user_input.lower().strip()

    # Context-aware follow-up handling
    follow_ups = [
        "tell me more",
        "explain more",
        "more details",
        "what about that",
        "continue"
    ]

    if any(phrase in message for phrase in follow_ups):

        if last_intent:
            for intent in intents:
                if intent["tag"] == last_intent:
                    return random.choice(intent["responses"])

        return "What topic would you like me to explain?"

    detected_intent = identify_intent(user_input)

    if detected_intent is None:
        return (
            "Sorry, I couldn't understand that. "
            "You can ask me about programming, AI, "
            "education or hobbies."
        )

    last_intent = detected_intent

    for intent in intents:

        if intent["tag"] == detected_intent:
            return random.choice(intent["responses"])

    return "Sorry, I don't have a response for that."


# ==========================================
# CONVERSATION LOGGING
# ==========================================

def save_history():

    with open("conversation_history.json", "w", encoding="utf-8") as file:
        json.dump(
            conversation_history,
            file,
            indent=4,
            ensure_ascii=False
        )


# ==========================================
# GUI APPLICATION
# ==========================================

root = tk.Tk()
root.title("ChatBuddy - AI Chatbot")
root.geometry("750x600")
root.configure(bg="#F1F5F9")


# Header
header = tk.Frame(root, bg="#1E293B", height=70)
header.pack(fill="x")

tk.Label(
    header,
    text="🤖 ChatBuddy",
    font=("Arial", 20, "bold"),
    bg="#1E293B",
    fg="white"
).pack(side="left", padx=20, pady=15)

tk.Label(
    header,
    text="AI Chatbot",
    font=("Arial", 11),
    bg="#1E293B",
    fg="#CBD5E1"
).pack(side="right", padx=20)


# Chat display
chat_area = scrolledtext.ScrolledText(
    root,
    wrap="word",
    font=("Arial", 11),
    bg="white",
    padx=15,
    pady=15,
    state="disabled"
)

chat_area.pack(fill="both", expand=True, padx=12, pady=12)

chat_area.tag_config(
    "user",
    foreground="#2563EB",
    font=("Arial", 10, "bold")
)

chat_area.tag_config(
    "bot",
    foreground="#059669",
    font=("Arial", 10, "bold")
)


# ==========================================
# DISPLAY MESSAGES
# ==========================================

def display_message(sender, message):

    chat_area.config(state="normal")

    chat_area.insert(tk.END, sender + ": ", sender.lower())
    chat_area.insert(tk.END, message + "\n\n")

    chat_area.config(state="disabled")
    chat_area.see(tk.END)


# ==========================================
# SEND MESSAGE
# ==========================================

def send_message(event=None):

    user_input = entry.get().strip()

    if not user_input:
        return

    entry.delete(0, tk.END)

    display_message("user", user_input)

    conversation_history.append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "user": user_input
    })

    response = get_response(user_input)

    display_message("bot", response)

    conversation_history[-1]["bot"] = response

    save_history()


# ==========================================
# INPUT AREA
# ==========================================

bottom = tk.Frame(root, bg="white")
bottom.pack(fill="x", padx=12, pady=(0, 12))

entry = tk.Entry(
    bottom,
    font=("Arial", 12),
    relief="flat"
)

entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=10,
    pady=12
)

entry.bind("<Return>", send_message)

send_button = tk.Button(
    bottom,
    text="Send",
    font=("Arial", 11, "bold"),
    bg="#2563EB",
    fg="white",
    padx=20,
    command=send_message
)

send_button.pack(side="right", padx=10, pady=8)


# ==========================================
# START APPLICATION
# ==========================================

display_message(
    "bot",
    "Hello! I'm ChatBuddy. Ask me about programming, AI, education or hobbies."
)

entry.focus()

root.protocol("WM_DELETE_WINDOW", lambda: (save_history(), root.destroy()))

root.mainloop()
