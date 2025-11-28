"""
POST request tool for submitting quiz answers
"""

import requests
import json
from langchain_core.tools import tool


@tool
def post_request(
    url: str,
    email: str,
    secret: str,
    quiz_url: str,
    answer: str | int | float | bool | dict | list
) -> str:
    """
    Submit an answer to a quiz endpoint via POST request.
    
    Args:
        url: The submission endpoint URL (extract from quiz page)
        email: Student email address
        secret: Secret authentication key
        quiz_url: The original quiz URL being answered
        answer: The answer (can be number, string, boolean, JSON object, or base64 string)
        
    Returns:
        JSON response from the server as a string
    """
    try:
        # Construct payload
        payload = {
            "email": email,
            "secret": secret,
            "url": quiz_url,
            "answer": answer,
        }

        # Send POST request
        response = requests.post(
            url,
            json=payload,
            timeout=30,
            headers={"Content-Type": "application/json"},
        )

        # Parse response
        try:
            response_data = response.json()
        except:
            response_data = {"raw_response": response.text}

        # Format output
        result = {
            "status_code": response.status_code,
            "response": response_data,
        }

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({
            "error": f"Failed to send POST request: {str(e)}",
            "url": url,
        })