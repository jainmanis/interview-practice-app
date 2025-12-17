# utils/openai_ops.py --> helper for openAI API calls
from openai import OpenAI

def get_llm_response_by_messages(messages, model, api_key,temperature, top_p):
    client = OpenAI(api_key=api_key)

    response = client.responses.create(
    model=model,
    input=messages,
    temperature=temperature,
    top_p=top_p
    )

    return response

def calculate_openai_api_cost(model, prompt_tokens, completion_tokens):
    # model prices per 1M tokens
    model_prices = {
        "gpt-4.1-mini": {"prompt": 0.4, "completion": 1.6}, 
        "gpt-4.1-nano": {"prompt": 0.1, "completion": 0.4},
    }

    if model not in model_prices:
        raise ValueError(f"Unknown model: {model}")

    prices = model_prices[model]
    cost = (prompt_tokens / 1000000) * prices["prompt"] + (completion_tokens / 1000000) * prices["completion"]
    return round(cost, 6)