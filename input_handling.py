from typing import *  # type: ignore
import os


def list_files_recursively(start_dir: str) -> List[str]:
    """
    Recursively lists all file paths found within the given start_dir.

    Args:
        start_dir (str): The path to the directory to start the search from.

    Returns:
        List[str]: A list of absolute file paths found in the directory tree.
    """

    file_paths: List[str] = []

    if not os.path.exists(start_dir):
        print(f"Error: Directory not found at '{start_dir}'")
        return file_paths

    if not os.path.isdir(start_dir):
        print(f"Error: Path is not a directory: '{start_dir}'")
        return file_paths

    for root, dirs, files in os.walk(start_dir):
        for filename in files:
            full_path = os.path.join(root, filename)
            file_paths.append(full_path)

    return file_paths


def parse_file_paths(input: str) -> Tuple[str, list[str]]:
    split = input.split(" ")
    paths: list[str] = []

    clean_text = ""

    for word in split:
        clean_text += " "

        if word.strip().startswith("%file:"):
            path = os.path.realpath(word[6:])
            paths.append(path)
            clean_text += path
            continue

        if word.strip().startswith("%dir:"):
            path = os.path.realpath(word[5:])

            for file in list_files_recursively(path):
                paths.append(file)

            clean_text += path
            continue

        clean_text += word.strip()

    return (clean_text.strip(), paths)


def get_file_contents_as_code_blocks(paths: list[str]) -> Tuple[str, ...]:
    results: list[str] = []
    for path in paths:
        builder: str = f'Contents of "{path}":\n```'
        builder += path.split(".")[-1] + "\n"

        try:
            with open(path, "r", encoding="utf-8") as rf:
                builder += rf.read()
        except:
            builder += "Ignore this file, it had invalid contents."

        builder += "\n```\n\n"
        results.append(builder)

    return tuple(results)


def join(question: str, files: Tuple[str, ...]) -> str:
    result = question + "\n\n"
    for file in files:
        result += file

    return result
