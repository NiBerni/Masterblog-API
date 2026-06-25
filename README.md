# Masterblog API

Masterblog API is a lightweight, dual-service web application designed for managing and interacting with blog posts. It
features a robust RESTful Flask backend that handles CRUD operations using local JSON storage, paired with a simple
Flask frontend delivering a clean, user-friendly interface.

## Prerequisites

- **Python:** Version 3.9 or higher
- **Package Manager:** `pip`

## Installation

Follow these steps to set up the project locally:

1. **Clone the repository:**

```shell script
git clone <repository-url>
   cd Masterblog-API
```

2. **Create and activate a virtual environment:**

```shell script
python -m venv venv
   
   # On macOS/Linux:
   source venv/bin/activate  
   
   # On Windows:
   venv\Scripts\activate
```

3. **Install the required dependencies:**
   *(Based on the internal imports, the application requires Flask, Flask-CORS, and Flask-Swagger-UI)*

```shell script
pip install flask flask-cors flask_swagger_ui
```

## Environment Variables

Create a `.env` file in the root directory of the project to manage your environment configurations. Below is a list of
recommended variables for running this application:

```shell script
# Flask Environment Configuration
FLASK_APP=backend/backend_app.py
FLASK_ENV=development
FLASK_DEBUG=1

# Application Ports
FRONTEND_PORT=5001
BACKEND_PORT=5002

# External URLs
API_BASE_URL=http://127.0.0.1:5002/api
```

## Running the Application

The application is split into a frontend UI and a backend API. You will need to start both services concurrently. Open
two separate terminal windows (ensure your virtual environment is activated in both).

**1. Start the Backend Service:**

```shell script
python backend/backend_app.py
```

*The backend API will initialize and listen on `http://0.0.0.0:5002`.*

**2. Start the Frontend Service:**

```shell script
python frontend/frontend_app.py
```

*The frontend interface will initialize and listen on `http://0.0.0.0:5001`.*

Once both servers are running, open your web browser and navigate to `http://127.0.0.1:5001` to use the application.

## API Documentation

The backend service exposes a RESTful API with the following endpoints:

- **`GET /api/posts`**
  Retrieves a list of all blog posts.
  *Query Parameters:* `sort` (field name), `direction` (`asc` or `desc`).

- **`GET /api/posts/search`**
  Searches for blog posts.
  *Query Parameters:* `title` (string), `content` (string).

- **`POST /api/posts`**
  Creates a new blog post.
  *Required JSON Payload:*

```python
{
        "title": "Your Post Title",
        "content": "Your post content goes here."
}
```

- **`PUT /api/posts/<post_id>`**
  Updates an existing blog post by its integer ID. Accepts `title` and/or `content` in the JSON payload.

- **`DELETE /api/posts/<post_id>`**
  Deletes a blog post matching the specified integer ID.