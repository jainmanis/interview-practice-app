from utils.openai_ops import *
from utils.helper_funcs import *
from utils.prompt_techniques import *

import streamlit as st
import os
from dotenv import load_dotenv, find_dotenv
_ = load_dotenv(find_dotenv())

openai_api_key = os.getenv('OPENAI_API_KEY')

if "api_key" not in st.session_state:
    st.session_state.api_key = openai_api_key

# If API key is still missing, ask the user
if not st.session_state.api_key:
    st.warning("OpenAI API key not found. Please enter your API key to continue.")

    api_key_input = st.text_input(
        "Enter OpenAI API Key",
        type="password",
        placeholder="sk-...",
    )

    if api_key_input:
        st.session_state.api_key = api_key_input
        st.success("API key saved for this session.")
        st.rerun()
else:
    st.success("API key loaded successfully.")


st.set_page_config(
    page_title="Interview Practice App",
    layout="centered",
    initial_sidebar_state="expanded",
)


# ---------------------------
# Prompt Techniques
# ---------------------------
PROMPT_TECHNIQUES = {
    "Zero-Shot": zero_shot_prompt,
    "Few-Shot": few_shot_prompt,
    "Chain-of-Thought": chain_of_thought_prompt,
    "Role-Based": role_based_prompt,
    "Context-Enriched": context_enriched_prompt
}

# Allow selecting once per session
# Initialize session state variables
if "prompt_strategy" not in st.session_state:
    st.session_state.prompt_strategy = None  # Not selected yet

# Show selectbox only if strategy is not selected
if st.session_state.prompt_strategy is None:
    selected_strategy = st.selectbox(
        "Select Prompt Strategy (one-time selection per session)",
        options=list(PROMPT_TECHNIQUES.keys())
    )
    if st.button("Confirm Strategy"):
        st.session_state.prompt_strategy = selected_strategy
        st.success(f"Prompt strategy '{st.session_state.prompt_strategy}' selected. Locked for this session.")
        st.rerun()
else:
    st.sidebar.markdown(f"**Prompt Strategy:** {st.session_state.prompt_strategy} (locked for this session)")

# ---------------------------
# Session State
# ---------------------------
MAX_QUESTIONS = 3

LLM_MODELS = [
    "gpt-4.1-mini",
    "gpt-4.1-nano",
]

DEFAULT_SESSION_STATE = {
    "llm_messages": [],
    "ui_messages": [],
    "interview_active": False,
    "question_count": 0,
    "total_cost": 0.0,
    "years_exp": 3,
    "llm_model": LLM_MODELS[0],
    "llm_temperature": 0.5,
    "llm_top_p": 0.9,
}

for key, default_value in DEFAULT_SESSION_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = default_value


# ---------------------------
# Sidebar
# ---------------------------
with st.sidebar:
    st.title("Interview Settings")

    st.session_state.llm_model = st.selectbox(
        "Select LLM Model",
        options=LLM_MODELS,
        index=LLM_MODELS.index(st.session_state.llm_model)
    )

    # Temperature slider
    st.session_state.llm_temperature = st.slider(
        "Temperature Parameter",
        min_value=0.0,
        max_value=2.0,
        value=st.session_state.llm_temperature,
        step=0.1,
        help="Lower = more deterministic, Higher = more creative"
    )

    # top_p slider
    st.session_state.llm_top_p = st.slider(
        "Top-p Parameter",
        min_value=0.0,
        max_value=1.0,
        value=st.session_state.llm_top_p,
        step=0.1,
        help="Lower values provides more conservative, repetitive output."
     )

    job_title = st.text_input("Job Title", placeholder="e.g. Software Engineer", key="job_title")
    years_exp = st.number_input("Years of Experience", min_value=0, max_value=40, key="years_exp")
    job_description = st.text_area(
        "Job Description",
        placeholder="Paste the job description here...",
        height=200,
        key="job_description"
    )

    if st.button("Generate Interview Questions", type="primary"):
        if not job_title or not job_description:
            st.warning("Please provide Job Title and Job Description.")
        elif st.session_state.prompt_strategy is None:
            st.warning("Please select the Prompt Strategy.")
        else:
            system_prompt_function = PROMPT_TECHNIQUES[st.session_state.prompt_strategy]
            system_prompt = system_prompt_function(job_title, years_exp, job_description, MAX_QUESTIONS)
            complete_system_prompt = system_prompt + "\n" + get_additional_system_prompt_rules()

            st.session_state.llm_messages = [
                {"role": "system", "content": complete_system_prompt},
                {"role": "developer", "content": "Start the mock interview. Ask the first question only."}
            ]
            
            with st.spinner("Preparing your question..."):
                response = get_llm_response_by_messages(st.session_state.llm_messages, st.session_state.llm_model, st.session_state.api_key,st.session_state.llm_temperature, st.session_state.llm_top_p)
            
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            cost = calculate_openai_api_cost(st.session_state.llm_model, input_tokens, output_tokens)

            first_question = response.output_text

            st.session_state.llm_messages.append(
                {"role": "assistant", "content": first_question}
            )

            st.session_state.ui_messages = [
                {"role": "assistant", "content": first_question}
            ]

            st.session_state.interview_active = True
            st.session_state.question_count = 1
            st.session_state.total_cost = st.session_state.total_cost + cost


    if st.button("Start New Session"):
        for key in st.session_state.keys():
            del st.session_state[key]

        # clear input fields
        st.session_state["job_title"] = ""
        st.session_state["years_exp"] = 3
        st.session_state["job_description"] = ""
        st.rerun()
    
    st.metric(label="Total Cost", value=f"${st.session_state.total_cost:.6f}")


# ---------------------------
# Main Page
# ---------------------------
st.header("Interview Practice Application")
st.info(f"""
Using LLM Model: {st.session_state.llm_model}  
Use the sidebar to configure your practice session and click 'Generate Interview Questions'!
""")

# ---------------------------
# Chat History
# ---------------------------
for msg in st.session_state.ui_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------------------
# User Answer
# ---------------------------
if st.session_state.interview_active:
    user_answer = st.chat_input("Your answer...")

    if user_answer:
        if check_for_prompt_injection(user_answer):
            st.warning("Your input may contain unsafe instructions. Please revise your answer.")
        else:
            st.session_state.ui_messages.append(
                {"role": "user", "content": user_answer}
            )
            st.session_state.llm_messages.append(
                {"role": "user", "content": user_answer}
            )

            # Next prompt
            if st.session_state.question_count < MAX_QUESTIONS:
                followup_prompt = (
                    "Evaluate the candidate's answer briefly and provide Feedback. Then ask the next interview question. Please highlight the next question, so it's clearly visible."
                )
            else:
                followup_prompt = (
                    "Evaluate the candidate's final answer and give an overall interview summary in a bullet point list."
                )

            st.session_state.llm_messages.append(
                {"role": "developer", "content": followup_prompt}
            )

            with st.spinner("Checking your answer..."):
                response = get_llm_response_by_messages(st.session_state.llm_messages, st.session_state.llm_model, st.session_state.api_key,st.session_state.llm_temperature, st.session_state.llm_top_p)

            assistant_reply = response.output_text

            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            cost = calculate_openai_api_cost(st.session_state.llm_model, input_tokens, output_tokens)
            st.session_state.total_cost = st.session_state.total_cost + cost

            st.session_state.llm_messages.append(
                {"role": "assistant", "content": assistant_reply}
            )
            st.session_state.ui_messages.append(
                {"role": "assistant", "content": assistant_reply}
            )

            st.session_state.question_count += 1

            # End Interview
            if st.session_state.question_count > MAX_QUESTIONS:
                st.session_state.interview_active = False

            st.rerun()