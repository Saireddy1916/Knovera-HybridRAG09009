import os
from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from openai import OpenAI


# 1. Load environment variables

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH, encoding="utf-8-sig", override=True)


# 2. Validate configuration


def validate_configuration():

    required_variables = [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_DEPLOYMENT",
    ]

    for variable in required_variables:
        if not os.getenv(variable, "").strip():
            raise ValueError(f"{variable} is missing")

        print(f"{variable}: FOUND")


# 3. Initialize OpenAI client


@lru_cache(maxsize=1)
def get_llm():

    validate_configuration()

    base_url = "https://socialmedia-openai-001.services.ai.azure.com/openai/v1/"

    print("Azure Base URL:", base_url)

    client = OpenAI(
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        base_url=base_url,
        timeout=30.0,
        max_retries=0,
    )

    return client


# 4. Generate AI response


def generate_response(system_prompt, user_prompt):

    client = get_llm()

    print("Actual SDK Base URL:", client.base_url)

    response = client.responses.create(
        model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        instructions=system_prompt,
        input=user_prompt,
        max_output_tokens=700,
        temperature=0,
        store=False,
    )

    return response.output_text


# 5. Test connection

if __name__ == "__main__":
    print("STARTING AZURE V1 CONNECTION TEST")

    answer = generate_response(
        "You are a helpful AI assistant.",
        "Reply only with: KnowledgeMind AI connected.",
    )

    print("\nAI Response:", answer)

    print("\nSUCCESS: Azure OpenAI connection working.")
