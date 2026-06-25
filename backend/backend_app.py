from flask import Flask, jsonify, request
from flask_cors import CORS
from services import blog_services

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route("/api/posts", methods=["GET"])
def get_posts():
    posts = blog_services.get_all_posts()
    return jsonify(posts), 200


@app.route("/api/posts", methods=["POST"])
def create_post():
    data = request.get_json()
    if not data or "title" not in data or "content" not in data:
        return jsonify({"error": "Missing required fields"}), 400
    new_post = blog_services.add_post(data["title"], data["content"])
    return jsonify(new_post), 201


@app.route("/api/posts/<int:post_id>", methods=["DELETE"])
def delete_post(post_id):
    success = blog_services.delete_post(post_id)
    if not success:
        return jsonify({"error": "Post not found"}), 404
    return jsonify({"message": "Post deleted successfully"}), 200


@app.route("/api/posts/<int:post_id>", methods=["PUT"])
def update_post(post_id):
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
