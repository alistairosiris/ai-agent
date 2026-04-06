import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function


def generate_content(client, messages, args):
    request = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt
        )
    )
    request_metadata = request.usage_metadata
    if not request_metadata:
        raise RuntimeError("API call failed. No metadata returned from prompt.")

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {request_metadata.prompt_token_count}")
        print(f"Response tokens: {request_metadata.candidates_token_count}")

    function_results = []
    if request.function_calls:
        for function_call in request.function_calls:
            function_call_result = call_function(function_call, args.verbose)

            if not function_call_result.parts or not function_call_result.parts[0].function_response or not \
                    function_call_result.parts[0].function_response.response:
                raise Exception(f"No response returned from {function_call.name}")

            function_results.append(function_call_result.parts[0])

            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

        if request.candidates:
            messages.extend([c.content for c in request.candidates])
        messages.append(types.Content(role="user", parts=function_results))

        return False
    else:
        return request.text


def main():
    parser = argparse.ArgumentParser(description="AI Agent")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini API key not found.")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        try:
            final_response = generate_content(client, messages, args)
            if final_response:
                print("Final response:")
                print(final_response)
                return
        except Exception as e:
            print(f"Error in generate_content: {e}")

    print("Maximum iterations (20) reached")
    sys.exit(1)


if __name__ == "__main__":
    main()
