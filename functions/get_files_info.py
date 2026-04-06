import os.path
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)"
            )
        }
    )
)


def get_files_info(working_directory, directory="."):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(abs_working_directory, directory))

        if not os.path.commonpath([abs_working_directory, target_directory]) == abs_working_directory:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_directory):
            return f'Error: "{directory}" is not a directory'

        with os.scandir(target_directory) as entries:
            result_list = []
            for entry in entries:
                result_list.append(
                    f"- {entry.name}: file_size={entry.stat().st_size} bytes, is_dir={entry.is_dir()}")

            return "\n".join(result_list)
    except Exception as e:
        return f"Error: {e}"
