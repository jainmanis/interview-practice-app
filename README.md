# Interview Practice App

A Streamlit-based web application that helps users practice job interviews using an AI-powered mock interviewer. The app dynamically generates interview questions, evaluates answers, provides constructive feedback, and tracks usage cost.

---

## Features

* AI-powered mock interview experience
* Role-specific interview questions
* Real-time feedback and model answers
* Tracks total LLM usage cost per session
* Configurable LLM model selection (limited to OPENAI models for now)

---

## Tech Stack

* **Python 3.9+**
* **Streamlit** – UI framework
* **OpenAI API** – LLM-powered interview logic

---

## Project Structure

```
interview-practice-app/
├── app.py                    # Main application
├── utils/
│   └── helper_funcs.py       # General Functions 
│   └── openai_ops.py         # OpenAI API interaction logic
│   └── prompt_techniques.py  # Prompt Techniques
├── .gitignore                # Git ignore rules
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

---

## Security Guards Implemented

### 1. Prompt Engineering Guards

* Prevents prompt injection attempts
* Restricts AI behavior to interview context only
* Enforces professional, safe, and relevant output

### 2. Usage Protection

* Limits number of interview questions per session

---

## Running the App

```bash
streamlit run app.py
```

Open your browser at:

```
http://localhost:8501
```

---

## How It Works

1. Choose Prompt Strategy
2. Enter job title, experience, and job description
3. Selects an LLM model from the sidebar
4. Set Temperature/Top_p parameters for OPENAI LLM
5. AI conducts a mock interview:

   * Asks one question at a time
   * Evaluates answers
   * Provides feedback and model answers
6. App tracks usage cost in Real-Time
7. Session ends automatically after max questions

---

## Acknowledgements

* Turing College resources
* Streamlit team
* OpenAI

---
