import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import WORKING_DIRECTORY, MAX_ITERATIONS

from functions.get_files_info import get_files_info, schema_get_files_info
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import write_file, schema_write_file

def call_function(function_call_part, verbose=False):
    if verbose == True:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    
    function_dictionary = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    function_name = function_call_part.name

    if function_name not in function_dictionary:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    args = dict(function_call_part.args)
    args["working_directory"] = WORKING_DIRECTORY
    function_result = function_dictionary[function_name](**args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

def main():
    load_dotenv()
    verbose = "--verbose" in sys.argv
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    if len(sys.argv) > 1:
        prompt = sys.argv[1]
    else:
        print("Error: no prompt provided.")
        sys.exit(1)
    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]
    
    iters = 0
    while True:
        iters += 1
        if iters > MAX_ITERATIONS:
            print(f"Maximum iterations ({MAX_ITERATIONS}) reached.")
            sys.exit(1)

        try:
            final_response = generate_content(client, messages, verbose)
            if final_response:
                print("Final response:")
                print(final_response)
                break
        except Exception as e:
            print(f"Error in generate_content: {e}")
    
def generate_content(client, messages, verbose):
    system_instruction = types.Content(
        role="system",
        parts=[types.Part(text="""
            You are a helpful AI coding agent.

            When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

            - List files and directories
            - Read file contents
            - Execute Python files with optional arguments
            - Write or overwrite files

            All paths you provide should be relative to the working directory.
            """)]
        )

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    response = client.models.generate_content(
        model='gemini-2.0-flash-001',
        contents=messages,  # list of Content objects
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_instruction
        ),
    )
    
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    if response.candidates:
        for candidate in response.candidates:
            if candidate.content:
                if isinstance(candidate.content, list):
                    for c in candidate.content:
                        if isinstance(c, types.Content):
                            messages.append(c)
                elif isinstance(candidate.content, types.Content):
                    messages.append(candidate.content)
        
    if not response.function_calls:
        return response.text

    responses = []
    if response.function_calls: 
        for fc in response.function_calls:
            function_result = call_function(fc, verbose)
            
            if not function_result.parts[0].function_response.response:
                raise Exception("Fatal exception, empty function call response")
            
            if verbose:
                print(f"-> {function_result.parts[0].function_response.response}")
            responses.append(function_result.parts[0])
        
        if not responses:
            raise Exception("no function responses generated, exiting.")
    messages.append(types.Content(role="model", parts=responses))

if __name__ == "__main__":
    main()
