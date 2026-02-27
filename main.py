import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompt import system_prompt
from call_function import available_functions, call_function
from model_adapter import OllamaDeepSeekAdapter




def main():
    #Parsing input from the CLI
    parser = argparse.ArgumentParser(description="AI-chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt should be added")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    function_responses = []

    #Creating role for the model to give a flow to the chats
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    #Loading API key from the .env
    # load_dotenv()
    # api_key = os.environ.get("GEMINI_API_KEY")
    # if not api_key:
    #     raise RuntimeError("No API key found")
    # client = genai.Client(api_key=api_key)

    adapter = OllamaDeepSeekAdapter()

    #Getting response from the model
    # 
    for _ in range(20):
        response = adapter.generate(messages, available_functions, system_prompt)

        tool_calls = adapter.extract_tool_calls(response)

        if tool_calls:
            for call in tool_calls:

                # create fake function_call object
                function_call = type("FunctionCall", (), {})()
                function_call.name = call["name"]
                function_call.args = call["args"]

                function_call_result = call_function(function_call)

                messages.append(function_call_result)

            continue

        else:
            print(adapter.extract_text(response))
            break
        
        
    

if __name__ == "__main__":
    main()
