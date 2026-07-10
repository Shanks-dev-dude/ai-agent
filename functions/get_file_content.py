import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Provides content of specified file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to specified file",
            ),
        },
        required=["file_path"]
    ),
)

def get_file_content(working_directory, file_path):
     try:
        working_dir_abs = os.path.abspath(working_directory)

        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        
        if not valid_target_file:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
    
        max_chars = 10000
        with open(target_file, "r") as file:
            content = file.read(max_chars)
            remainder = file.read(1)
            if remainder:
                content += f'[...File "{file_path}" truncated at {max_chars} characters]'
        return content
        
     except Exception as e:
        return f"Error: {e}"