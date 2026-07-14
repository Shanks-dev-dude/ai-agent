import os
import argparse
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("API Key Not Found")

    client = genai.Client(api_key=api_key)
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]
    
    for _ in range(20):
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt, temperature=0),
        )
        messages.append(response.candidates[0].content)

        if response.usage_metadata is None:
            raise RuntimeError("Failed API Request")
    
        if response.function_calls:
            for function_call in response.function_calls:
                result_message = call_function(function_call, args.verbose)
                if not result_message["content"]:
                    raise Exception("Content can't be empty")
                if args.verbose:
                    print(f"-> {result_message['content']}")
                
                tool_response_content = types.Content(
                    role="tool",
                    parts=[
                        types.Part.from_function_response(
                            name=function_call.name,
                            response={
                                "result": result_message["content"]
                            },
                        )
                    ],
                )

                messages.append(tool_response_content)
        
        else:
            print(response.text)
            return
    
    print("Agent failed to produce a final response after max iterations")
    sys.exit(1)

if __name__ == "__main__":
    main()
