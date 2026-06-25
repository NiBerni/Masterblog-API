"""
Provides utilities for managing blog posts, including loading, saving,
searching, adding, deleting, and updating posts.

This module offers a simple interface for interacting with a collection of
blog posts stored in a JSON file. It defines functions to perform common
CRUD (Create, Read, Update, Delete) operations on post data, handling file
I/O and JSON serialization/deserialization. The module ensures data
integrity by managing unique post identifiers and gracefully handling
file-related errors.
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE_PATH = os.path.abspath(os.path.join(BASE_DIR, "data.json"))


def load_posts() -> list[dict]:
    """
    This function attempts to load blog post data from a predefined JSON file path.
    If the specified data file does not exist, it initializes and returns an empty list,
    indicating no posts are available yet. It robustly handles potential issues that
    might arise during the file reading process or when parsing the JSON content.
    Specifically, if the file cannot be opened or read due to an IOError, or if the
    file's content is not valid JSON, a `json.JSONDecodeError` occurs. In either
    of these error scenarios, the function gracefully recovers by returning an empty
    list, preventing application crashes and ensuring a consistent return type.

    :return: A list of dictionaries, where each dictionary represents a single blog post.
             Returns an empty list if the data file does not exist or if an error
             occurs during file reading or JSON decoding.
    """
    if not os.path.exists(DATA_FILE_PATH):
        return []
    try:
        with open(DATA_FILE_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        return []


def save_posts(posts: list[dict]) -> bool:
    """
    Saves a list of post dictionaries to a JSON file.

    This function takes a list of post dictionaries and serializes them into a JSON format,
    writing the output to a predefined data file path. It ensures that the data is stored
    with proper indentation and handles non-ASCII characters correctly. The function reports
    the success or failure of the file operation, returning a boolean indicator based on
    the outcome of the file writing process.

    :param posts: A list of dictionaries, where each dictionary represents a post to be saved.
                  Each post dictionary is expected to contain keys and values relevant to
                  a blog post or similar content that can be serialized to JSON.
    :returns: True if the posts were successfully written to the file, False if an IOError
              occurred during the writing process, indicating a failure to save the data.
    :raises IOError: If an input/output operation fails during the file writing process.
                     This could occur due to issues such as insufficient permissions to
                     write to the target file path, disk full errors, or other file system
                     related problems.
    """
    try:
        with open(DATA_FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(posts, file, indent=4, ensure_ascii=False)
        return True
    except IOError:
        return False


def get_all_posts() -> list:
    """
    Retrieves a comprehensive list of all available posts from the underlying data source.

    :returns: A list containing all post data objects.
    """
    return load_posts()


def search_posts(search_title: str | None, search_content: str | None) -> list[dict]:
    """
    This function searches through all available posts, filtering them based on provided
    title and content keywords. The search is performed in a case-insensitive manner,
    checking if the search string is a substring of the post's title or content.
    If both `search_title` and `search_content` are provided, a post must match
    both criteria to be included in the results. If either parameter is `None`,
    that particular filtering criterion is skipped.

    :param search_title: An optional string representing the title keyword to search for.
                         If `None`, title-based filtering is not applied.
    :param search_content: An optional string representing the content keyword to search
                           for. If `None`, content-based filtering is not applied.
    :return: A list of dictionaries, where each dictionary represents a post that
             matches the specified search criteria. If no posts match the criteria,
             an empty list is returned.
    """
    posts = get_all_posts()
    matching_posts = []

    for post in posts:
        title_match = True
        content_match = True

        if search_title:
            title_match = search_title.lower() in post["title"].lower()

        if search_content:
            content_match = search_content.lower() in post["content"].lower()

        if title_match and content_match:
            matching_posts.append(post)
    return matching_posts


def add_post(title: str, content: str) -> dict:
    """
    Adds a new post to the collection of existing posts, assigning it a unique
    identifier.

    This function first retrieves the current list of posts from storage. It then
    determines the next available unique integer ID by identifying the maximum ID
    among any existing posts and incrementing it by one, or starting with 1 if
    no posts exist. A new post dictionary is constructed using the provided title
    and content, along with the newly generated ID. The new post is appended to
    the list, and the entire updated collection of posts is persisted back to
    storage. Finally, the newly created post dictionary is returned, which
    includes its assigned ID.

    :param title: The title string for the new post.
    :param content: The main body content string of the new post.
    :return: A dictionary representing the newly added post. This dictionary
             includes the generated unique identifier, the provided title,
             and the provided content.
    """
    posts = load_posts()
    new_id = 1
    if posts:
        new_id = max(post.get("id", 0) for post in posts) + 1

    new_post = {"id": new_id, "title": title, "content": content}
    posts.append(new_post)
    save_posts(posts)

    return new_post


def delete_post(post_id: int) -> bool:
    """
    This function attempts to remove a specific post from the existing collection of
    posts based on its unique identifier. It loads all current posts, filters out
    the post matching the provided `post_id`, and then saves the modified list of
    posts if a removal occurred. It indicates the success or failure of the
    deletion operation.

    :param post_id: The unique integer identifier of the post to be deleted.
    :type post_id: :class:`int`
    :returns: ``True`` if a post was successfully found and deleted, ``False``
              otherwise (e.g., if the `post_id` did not correspond to any
              existing post).
    :rtype: :class:`bool`
    """
    posts = load_posts()

    # Filter out the post with the given id
    updated_posts = [post for post in posts if post.get("id") != post_id]
    if len(posts) > len(updated_posts):
        save_posts(updated_posts)
        return True

    return False


def fetch_post_by_id(post_id: int) -> dict | None:
    """
    Retrieves a single post by its unique identifier from the collection of all
    available posts. It searches through the global list of posts and returns the
    first post that matches the specified ID. If no post with the given ID is
    found, it returns None.

    :param post_id: The unique integer identifier of the post to retrieve.
    :returns: The post dictionary if a matching post is found, otherwise None.
    :raises: This function does not explicitly raise any exceptions.
    :notes: This function relies on `get_all_posts()` to retrieve the list of
        posts. The performance of this function depends on the size of the post
        collection returned by `get_all_posts()` and may not be efficient for
        very large collections.
    """
    posts = get_all_posts()

    for post in posts:
        if post.get("id") == post_id:
            return post
    return None


def update_post(post_id: int, title: str, content: str) -> dict | None:
    """
    Updates an existing post identified by its ID with a new title and content.

    The function retrieves all posts, searches for the post matching the provided
    ``post_id``. If found, it modifies the post's title and content, and then
    persists the updated list of posts back to the data file. If no post with the
    given ID is found, no update occurs.

    :param post_id: The unique identifier of the post to be updated.
    :param title: The new title for the post.
    :param content: The new content body for the post.
    :return: The dictionary representing the updated post if the
             update was successful, or ``None`` if a post with the specified
             ``post_id`` could not be found.
    """
    posts = get_all_posts()

    for post in posts:
        if post.get("id") == post_id:
            post["title"] = title
            post["content"] = content

            with open(DATA_FILE_PATH, "w", encoding="utf-8") as file:
                json.dump(posts, file, indent=4)

            return post

    return None
