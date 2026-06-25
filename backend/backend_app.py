"""
Provides a RESTful API for managing blog posts.

This module sets up a Flask application to expose endpoints for various
blog post operations, including retrieving, searching, creating, updating,
and deleting posts. It integrates with `flask_cors` to handle Cross-Origin
Resource Sharing and uses a `blog_services` module for core business logic
and data persistence. The API supports optional sorting for post retrieval
and content-based searching.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_swagger_ui import get_swaggerui_blueprint
from services import blog_services

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

SWAGGER_URL = "/api/docs"
API_URL = "/static/masterblog.json"

swagger_ui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL, API_URL, config={"app_name": "Masterblog API"}
)
app.register_blueprint(swagger_ui_blueprint, url_prefix=SWAGGER_URL)

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route("/api/posts", methods=["GET"])
def get_posts():
    """
    Retrieves a list of all blog posts, with optional sorting capabilities based
    on query parameters.

    This endpoint fetches all available blog posts from the blog service. Clients
    can specify a 'sort' query parameter to sort the posts by a particular field
    and a 'direction' query parameter to specify the sorting order
    (ascending or descending). If an invalid sorting direction is provided,
    a bad request error is returned.

    :param sort_field: The name of the post attribute to use for sorting
                       the list of posts. This parameter is optional.
                       If not provided, posts are returned in their
                       default order.
    :type sort_field: str, optional
    :param sort_direction: The direction for sorting. Accepted values are
                           "asc" for ascending order and "desc" for
                           descending order. This parameter is optional
                           and only considered if `sort_field` is also
                           provided. If `sort_field` is present but
                           `sort_direction` is not, it defaults to
                           ascending order.
    :type sort_direction: str, optional
    :return: A tuple containing a Flask response object and an HTTP
             status code. If the request is successful, it returns a
             JSON array of blog post dictionaries along with a 200
             OK status. If an invalid `sort_direction` is provided,
             it returns a JSON object with an "error" message and a
             400 Bad Request status.
    :rtype: tuple[flask.Response, int]
    """
    posts = blog_services.get_all_posts()

    sort_field = request.args.get("sort")
    sort_direction = request.args.get("direction")

    if sort_direction and sort_direction not in ["asc", "desc"]:
        return jsonify({"error": "Invalid sort direction"}), 400

    if sort_field:
        is_reverse = sort_direction == "desc"
        posts.sort(key=lambda post: post.get(sort_field, ""), reverse=is_reverse)

    return jsonify(posts), 200


@app.route("/api/posts/search", methods=["GET"])
def search_posts():
    """
    Handles GET requests to the `/api/posts/search` endpoint.

    This function extracts optional `title` and `content` search query parameters
    from the request URL. It then invokes the `blog_services.search_posts` function
    with these parameters to retrieve a list of blog posts that match the criteria.
    The matching posts are returned as a JSON response with an HTTP status code
    of 200.

    :param title_query: The title string to search for in blog posts. This parameter
        is optional and defaults to None if not provided in the URL query.
    :type title_query: str or None
    :param content_query: The content string to search for within blog posts. This
        parameter is optional and defaults to None if not provided in the URL query.
    :type content_query: str or None
    :return: A Flask response object containing a JSON array of matching blog posts.
    :rtype: :class:`flask.Response`
    :raises: None
    """
    title_query = request.args.get("title")
    content_query = request.args.get("content")

    matching_posts = blog_services.search_posts(title_query, content_query)

    return jsonify(matching_posts), 200


@app.route("/api/posts", methods=["POST"])
def create_post():
    """
    This function handles the HTTP POST request to create a new blog post.
    It expects a JSON payload in the request body containing 'title' and
    'content' fields. It validates the presence of these fields and, if
    valid, delegates the post creation to the blog service. The newly
    created post's data is then returned.

    :returns: A JSON response containing either the newly created post's
        details (on success, HTTP 201) or an error message (on failure,
        HTTP 400).
    :rtype: flask.Response
    :notes:
        The request body must be a JSON object.
        It is expected to contain 'title' (str) and 'content' (str) keys.
        - On successful creation, a 201 Created status code is returned
          with the new post's data, which includes the generated ID.
        - If 'title' or 'content' fields are missing in the request JSON,
          a 400 Bad Request status code is returned with an error message
          indicating the missing fields.
    """
    data = request.get_json()
    if not data or "title" not in data or "content" not in data:
        return jsonify({"error": "Missing required fields"}), 400
    new_post = blog_services.add_post(data["title"], data["content"])
    return jsonify(new_post), 201


@app.route("/api/posts/<int:post_id>", methods=["DELETE"])
def delete_post(post_id):
    """
    Handles the deletion of a blog post by its unique identifier.

    This function processes HTTP DELETE requests directed at the `/api/posts/<int:post_id>`
    endpoint. It delegates the actual deletion logic to the blog services layer.
    If the deletion is successful, it returns a success message. If the post
    specified by the ID is not found, it returns an appropriate error message.

    :param post_id: The unique integer identifier of the blog post to be deleted.
    :returns: A tuple containing a JSON response and an HTTP status code.
              - On successful deletion: `({"message": "Post deleted successfully"}, 200)`
              - If the post is not found: `({"error": "Post not found"}, 404)`
    """
    success = blog_services.delete_post(post_id)
    if not success:
        return jsonify({"error": "Post not found"}), 404
    return jsonify({"message": "Post deleted successfully"}), 200


@app.route("/api/posts/<int:post_id>", methods=["PUT"])
def update_post(post_id):
    """
    This function handles PUT requests to update an existing blog post identified by its unique
    integer ID. It first attempts to retrieve the post from the blog services. If the post
    is not found, it returns a JSON error response with a 404 status. Otherwise, it
    parses the incoming JSON request body to extract new values for the post's title
    and content, defaulting to the existing values if new ones are not provided.
    Finally, it calls the blog services to update the post and returns the updated
    post data as a JSON response with a 200 status code.

    :param post_id: The unique integer identifier of the blog post to be updated.
    :type post_id: int
    :return: A tuple containing a JSON response and an HTTP status code. The JSON
        response includes the updated post data if successful, or an error
        message if the post is not found.
    :rtype: tuple[flask.Response, int]
    """
    post = blog_services.fetch_post_by_id(post_id)
    if not post:
        return jsonify({"error": "Post not found"}), 404
    data = request.get_json() or {}
    title = data.get("title", post.get("title"))
    content = data.get("content", post.get("content"))
    updated_post = blog_services.update_post(post_id, title, content)
    return jsonify(updated_post), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
