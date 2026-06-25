import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE_PATH = os.path.abspath(os.path.join(BASE_DIR, "data.json"))


def load_posts() -> list[dict]:
    """"""
    if not os.path.exists(DATA_FILE_PATH):
        return []
    try:
        with open(DATA_FILE_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        return []


def save_posts(posts: list[dict]) -> bool:
    try:
        with open(DATA_FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(posts, file, indent=4, ensure_ascii=False)
        return True
    except IOError:
        return False


def get_all_posts() -> list:
    """ """
    return load_posts()


def add_post(title: str, content: str) -> dict:
    """
    Adds a new blog post to the JSON storage file.

    Reads existing posts, generates a new unique ID based on the highest existing ID,
    appends the new post, and saves the updated list back to the file.

    :param author: The author of the blog post.
    :param title: The title of the blog post.
    :param content: The content of the blog post.
    :return: The newly created blog post dictionary.
    :rtype: dict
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
    Deletes a blog post with the specified ID from the JSON storage file.

    Reads the existing posts, filters out the post matching the given ID,
    and saves the updated list back to the file.

    :param post_id: The unique identifier of the blog post to delete.
    :return: True if a post was successfully deleted, False otherwise.
    :rtype: bool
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
    Fetches a specific blog post by its ID from the storage file.

    :param post_id: The unique identifier of the blog post.
    :return: The blog post dictionary if found, otherwise None.
    :rtype: dict or None
    """
    posts = get_all_posts()

    for post in posts:
        if post.get("id") == post_id:
            return post
    return None


def update_post(post_id: int, title: str, content: str) -> dict | None:
    """
    Updates an existing blog post in the JSON storage file.

    :param post_id: The unique identifier of the blog post to update.
    :param author: The updated author of the blog post.
    :param title: The updated title of the blog post.
    :param content: The updated content of the blog post.
    :return: The updated blog post dictionary if successful, otherwise None.
    :rtype: dict or None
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
