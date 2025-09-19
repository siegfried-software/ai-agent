import os
from google.genai import types

def write_file(working_directory, file_path, content):
    absolute_working = os.path.abspath(working_directory)
    full_path = os.path.join(working_directory, file_path)
    absolute_target = os.path.abspath(full_path)

    #Essential guardrail for agent
    if os.path.commonpath([absolute_working, absolute_target]) != absolute_working:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    
    if os.path.exists(absolute_target) != True:
        try:
            os.makedirs(os.path.dirname(absolute_target), exist_ok=True)
        except Exception as e:
            return f'Error: directory creation failed: "{file_path}"'

    try:
        with open(absolute_target, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: writing to file failed: "{file_path}"'

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a file within the working directory. If the file doesn't exists, it creates it.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to write content to, relative to the working directory.", 
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write into the specified file",
            ),
        },
        required=["file_path", "content"],    
    ),
)

