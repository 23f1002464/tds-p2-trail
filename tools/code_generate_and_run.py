"""
Code execution tool
Runs Python code in a subprocess for data analysis tasks
"""

import subprocess
import tempfile
from pathlib import Path
from langchain_core.tools import tool


@tool
def run_code(code: str) -> str:
    """
    Execute Python code and return the output.
    Use this for data processing, analysis, and visualization.
    
    The code should:
    - Print results to stdout
    - Save any output files to LLMFiles/ directory
    - Handle errors gracefully
    
    Args:
        code: Python code to execute
        
    Returns:
        The stdout output from the code execution, or error message
    """
    try:
        # Create LLMFiles directory if it doesn't exist
        Path("LLMFiles").mkdir(exist_ok=True)

        # Create temporary file for code
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            temp_file = f.name

        # Execute code
        result = subprocess.run(
            ["python", temp_file],
            capture_output=True,
            text=True,
            timeout=120,  # 2 minute timeout
            cwd=".",
        )

        # Clean up temp file
        Path(temp_file).unlink()

        # Combine stdout and stderr
        output = result.stdout
        if result.stderr:
            output += f"\n\nSTDERR:\n{result.stderr}"

        if result.returncode != 0:
            output = f"Code execution failed (exit code {result.returncode}):\n{output}"

        return output

    except subprocess.TimeoutExpired:
        return "Error: Code execution timed out (120s limit)"
    except Exception as e:
        return f"Error executing code: {str(e)}"