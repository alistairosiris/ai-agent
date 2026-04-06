import os
import types
from google.genai import types

from config import MAX_FILE_READ_CHARS

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Reads the content of a file up to the first {MAX_FILE_READ_CHARS} characters",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the target file relative to the working directory"
            )
        },
        required=["file_path"]
    )

)


def get_file_content(working_directory, file_path):
    try:
        abs_working_directory = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_directory, file_path))

        if not os.path.commonpath([abs_working_directory, target_file]) == abs_working_directory:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file, "r") as f:
            file_content_string = f.read(MAX_FILE_READ_CHARS)
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_FILE_READ_CHARS} characters]'

            return file_content_string



    except Exception as e:
        return f"Error: {e}"
