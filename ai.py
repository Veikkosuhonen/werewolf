from openai import OpenAI
import os
from dotenv import load_dotenv
import re

from console import console

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

input_tokens_used = 0
output_tokens_used = 0

def generate_completion(messages, model="google/gemini-2.5-flash-preview-09-2025", max_tokens=4000, temperature=0.8):
    """
    Generate a completion using OpenAI's API.
    
    Args:
        messages (list): A list of messages to send to the API
        model (str): The model to use (default: google/gemini-2.5-flash-lite)
        max_tokens (int): Maximum tokens to generate (default: 100)
        temperature (float): Sampling temperature 0-1 (default: 0.7)
    
    Returns:
        str: The generated completion text
    """
    response = None
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )

        global input_tokens_used
        global output_tokens_used
        input_tokens_used += response.usage.prompt_tokens if response.usage and response.usage.prompt_tokens else 0
        output_tokens_used += response.usage.completion_tokens if response.usage and response.usage.completion_tokens else 0

        text = response.choices[0].message.content
        
        console.print(f"[grey50][Debug]Total Input: {input_tokens_used}, Total Output: {output_tokens_used}[/grey50]")

        return text.strip() if text else ""

    except Exception as e:
        raise RuntimeError(f"Error generating completion: {e}, {response}") from e
