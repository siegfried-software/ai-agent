import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    absolute_working = os.path.abspath(working_directory)
    full_path = os.path.join(working_directory, directory)
    absolute_target = os.path.abspath(full_path)

    #Essential guardrail for agent
    if os.path.commonpath([absolute_working, absolute_target]) != absolute_working:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if os.path.isdir(absolute_target) != True:
        return f'Error: "{directory}" is not a directory'
    
    contents = os.listdir(absolute_target)
    try:
        file_data = []
        for file in contents:
            file_path = os.path.join(absolute_target, file)
            file_size = os.path.getsize(file_path)
            is_directory = os.path.isdir(file_path)
            file_data.append(f'- {file}: file_size={file_size}, is_dir={is_directory}')
        return "\n".join(file_data)
    except Exception as e:
        return f'Error: unable to list files: {e}'

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

