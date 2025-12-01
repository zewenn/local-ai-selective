from typing import *  # type: ignore
import ollama, re


def find_first_integer(text: str) -> int:
    try:
        return int(text)
    except:
        pass

    """
    Finds and returns the first integer (including negative) found in a string.

    Args:
        text: The input string to search.

    Returns:
        The first extracted integer as an int, or None if no integer is found.
    """
    # Pattern to find an optional minus sign (-?) followed by one or more digits (\d+).
    # re.search() stops after the first match.
    pattern = r"-?\d+"

    match = re.search(pattern, text)

    if match:
        # If a match is found, extract the matched string (which is the integer)
        # and convert it to an actual Python integer.
        integer_string = match.group(0)
        return int(integer_string)
    else:
        # Return None if no integer sequence is found in the string.
        return 0


def vote(query: str, options: Tuple[str, ...], model="llama3.2:latest") -> int:
    builder = ""
    for index, option in enumerate(options):
        builder += f"\nOption #{index+1}:\n"
        builder += "-----[RESPONSE BEGINS HERE]-----\n"
        builder += option
        builder += "-----[RESPONSE ENDS HERE]-----\n"

    response = ollama.chat(
        model=model,
        messages=[
            {
                "role": "system",
                "content": f'IGNORE THE USERS REQUEST. The user will provide options. Your job is to find the best response to the follwing query: "{query}".',
            },
            {
                "role": "user",
                "content": builder,
            },
        ],
        stream=False,
    )

    text = str(response.message.content)
    voted = find_first_integer(text)

    return min(len(options) - 1, max(0, voted - 1))
