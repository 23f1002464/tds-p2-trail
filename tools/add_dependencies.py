"""
Dependency installer tool
Dynamically installs Python packages as needed
"""

import subprocess
from langchain_core.tools import tool


@tool
def add_dependencies(packages: str) -> str:
    """
    Install Python packages dynamically using pip.
    Use this when you need packages that aren't already installed.
    
    Args:
        packages: Space-separated list of package names (e.g., "pandas numpy matplotlib")
        
    Returns:
        Success or error message
    """
    try:
        # Split packages
        package_list = packages.strip().split()

        if not package_list:
            return "No packages specified"

        # Install packages
        result = subprocess.run(
            ["pip", "install", "--quiet"] + package_list,
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode == 0:
            return f"Successfully installed: {', '.join(package_list)}"
        else:
            return f"Installation failed:\n{result.stderr}"

    except subprocess.TimeoutExpired:
        return "Error: Package installation timed out"
    except Exception as e:
        return f"Error installing packages: {str(e)}"