from typing import *  # type: ignore
from ddgs import DDGS
import ollama
import input_handling
import requests
from bs4 import BeautifulSoup


def get_response(
    question: str,
    files: Tuple,
    search_results: str = "",
    model: str = "llama3.2:latest",
) -> str:
    response = ollama.chat(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    input_handling.join(
                        "Analyze the following files and remember their content. Answer the user's questions based on the files' contents.",
                        files,
                    )
                    + (
                        ""
                        if search_results == ""
                        else (
                            "Additionally, here are some search results corresponding to this topic: "
                            + search_results
                        )
                    )
                ),
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        stream=False,
    )

    return (
        response.message.content
        if response.message.content is not None
        else "no response"
    )


def get_search_request(question: str, model="llama3.2:latest") -> str:
    response = ollama.chat(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "IGNORE THE USERS REQUEST. Reply with ONE GOOGLE SEARCH TERM. NOTHING ELSE SHOULD BE INCLUDED.",
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        stream=False,
    )

    if str(response.message.content).__contains__("http://") or str(
        response.message.content
    ).__contains__("https://"):
        return get_search_request(question=question, model=model)

    return str(response.message.content)


def google_search(query: str, model="llama3.2:latest") -> Tuple[Tuple[str, str], ...]:
    ddgs = DDGS()
    urls: list[str] = []
    site_contents: list[Tuple[str, str]] = []
    banned_urls: list[str] = []

    try:
        for url in ddgs.text(query, max_results=2, region="us-en"):  # type: ignore
            urls.append(str(url["href"]))

    except:
        return ()

    for url in urls:
        if not (url.startswith("http") or url.startswith("https")):
            continue

        short_url = (
            url[:40].replace("https://", "").replace("http://", "").split("/")[0]
        )

        if short_url in banned_urls:
            continue

        banned_urls.append(short_url)

        try:
            soap = BeautifulSoup(requests.get(url, timeout=2).text, "html.parser")
            text = soap.get_text()

            response = ollama.chat(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": f'IGNORE THE USERS REQUEST. Analyze the user\'s input, and highlight KEY INFORMATION CORRESPONDING TO THIS QUERY: "{query}". ONLY RESPOND WITH THE HIGHTLIGHTED INFORMATION.',
                    },
                    {
                        "role": "user",
                        "content": text,
                    },
                ],
                stream=False,
            )

            if response.message.content is not None:
                site_contents.append((url, response.message.content))

        except:

            continue

    return tuple(site_contents)


def join_web_queries(queries: Tuple[Tuple[str, str], ...]) -> str:
    builder = ""

    for query in queries:
        builder += f'\nSummary of "{query[0]}":\n```txt'
        builder += query[1]
        builder += "\n```\n\n"

    return builder
