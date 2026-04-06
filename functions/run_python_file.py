import os.path
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a Python script",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the .py file to run relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="A list of CLI arguments to run the script with (default is none)",
                items=types.Schema(
                    type=types.Type.STRING
                )
            )
        },
        required=["file_path"]
    )
)


def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_directory, file_path))

        if not os.path.commonpath([abs_working_directory, target_file]) == abs_working_directory:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        if args:
            command.extend(args)

        command_run = subprocess.run(command, capture_output=True, text=True, timeout=30)
        output = []

        if command_run.returncode:  # non-zero exit code
            output.append(f"Process exited with code {command_run.returncode}")

        if not command_run.stdout and not command_run.stderr:
            output.append("No output produced")

        if output:
            return "\n".join(output)
        else:
            output = [
                f"STDOUT: {command_run.stdout}",
                f"STDERR: {command_run.stderr}"
            ]

            return "\n".join(output)


    except Exception as e:
        return f"Error: executing Python file: {e}"
