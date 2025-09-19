import os
from config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    absolute_working = os.path.abspath(working_directory)
    full_path = os.path.join(working_directory, file_path)
    absolute_target = os.path.abspath(full_path)

    #Essential guardrail for agent
    if os.path.commonpath([absolute_working, absolute_target]) != absolute_working:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if os.path.isfile(absolute_target) != True:
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        with open(absolute_target, "r") as f:
            file_content_string = f.read(MAX_CHARS + 1)
            if len(file_content_string) > MAX_CHARS:
                file_content_string = file_content_string[:MAX_CHARS] + f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return file_content_string
    except Exception as e:
        return f'Error: unable to get files {e}'

schema_get_file_content= types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns string contents from a specified file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read content from, relative to the working directory.", 
            ),
        },
    ),
)

