from openai import OpenAI
import os
from dotenv import load_dotenv
import re

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

def generate_completion(messages, model="openai/gpt-oss-120b", max_tokens=1000, temperature=0.7):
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

        text = response.choices[0].message.content
        print(f"\nGenerated text: {text}\n")  # Debugging output

        return text.strip() if text else ""

    except Exception as e:
        raise RuntimeError(f"Error generating completion: {e}, {response}") from e
