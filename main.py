import input_handling, response, voting
import sys
import threading
from typing import *  # type: ignore
import concurrent.futures


def get_response(
    query: str, files_contents: Tuple[str, ...], do_web_search: bool = False
) -> str:
    search_results = ""
    if do_web_search:
        search = response.get_search_request(query)
        summaries = response.google_search(str(search))
        search_results = response.join_web_queries(summaries)

    return response.get_response(query, files_contents, search_results=search_results)


def multi_thread_function_and_collect(query: str, iter_count: int = 3):
    search_web: bool = query.__contains__("%use(web)")
    query = query.replace("%use(web)", "")

    parsed = input_handling.parse_file_paths(query)

    query = parsed[0]
    files_contets = input_handling.get_file_contents_as_code_blocks(parsed[1])

    # The list of inputs for your function
    items_to_process = [f"Chat {i + 1}" for i in range(0, iter_count)]

    # The list to store the returned values
    results = []

    # Set the maximum number of worker threads (e.g., 5)
    MAX_THREADS = 5

    # Use ThreadPoolExecutor to manage the thread pool
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:

        # 1. Submit the tasks and collect the Future objects
        # futures_to_item is a dictionary mapping Future objects to their original input
        futures = {
            executor.submit(get_response, query, files_contets, search_web): item
            for item in items_to_process
        }

        # 2. Iterate over the completed futures and retrieve the results
        # as_completed() yields futures as they complete, not in the order they were submitted
        for future in concurrent.futures.as_completed(futures):
            item = futures[future]
            try:
                # Get the return value from the completed function
                result = future.result()
                results.append(result)
                print(f"Generated {item}")
            except Exception as exc:
                print(f"Error: {exc}")

    return results


def main(query: str) -> None:
    responses: Tuple[str, ...] = tuple(multi_thread_function_and_collect(query))

    voted = voting.vote(query, responses)
    print(voted)
    print(responses[voted])


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]))
