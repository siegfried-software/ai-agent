import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    absolute_working = os.path.abspath(working_directory)
    full_path = os.path.join(working_directory, file_path)
    absolute_target = os.path.abspath(full_path)

    #Essential guardrail for agent
    if os.path.commonpath([absolute_working, absolute_target]) != absolute_working:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if os.path.exists(absolute_target) != True:
        return f'Error: File "{file_path}" not found.'

    if file_path.endswith(".py") != True:
        return f'Error: "{file_path}" is not a Python file.'

    try:
        commands = ["python3", absolute_target]
        if args:
            commands.extend(args)
         
        completed_process = subprocess.run(
            commands,
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE,
            cwd=absolute_working,
            timeout=30,
            text=True
            )
        output = []

        if completed_process.stdout:
            output.append(f"STDOUT:\n{completed_process.stdout}")
        if completed_process.stderr:
            output.append(f"STDERR:\n{completed_process.stderr}")
        if completed_process.returncode != 0:
            output.append(f"Process exited with code {completed_process.returncode}")

        return "\n".join(output) if output else "No output produced."
    except Exception as e:
        return f'Error: executing Python file: {e}'

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the specified python file within the working directory and returns the output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the specified python file to run, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional argument.",
                ),
                description="Array of optional arguments to be passed into the specified file to run.",
            ),
        },
        required=["file_path"],    
    ),
)

