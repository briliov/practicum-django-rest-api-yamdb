# API for YaMDb

![Python](https://img.shields.io/badge/python-black?style=for-the-badge&logo=python&logoColor=ffdd54)
![Django](https://img.shields.io/badge/django-black.svg?style=for-the-badge&logo=django&logoColor=3CB371)
![DRF](https://img.shields.io/badge/DRF-black?style=for-the-badge&logo=django&logoColor=red)
![JWT](https://img.shields.io/badge/JWT-black?style=for-the-badge&logo=jsonwebtokens&logoColor=white)
![Swagger](https://img.shields.io/badge/Swagger-black?style=for-the-badge&logo=swagger&logoColor=85EA2D)
![OpenAPI Initiative](https://img.shields.io/badge/OpenAPI-black?style=for-the-badge&logo=openapiinitiative&logoColor=white)
![Redoc](https://img.shields.io/badge/Redoc-black?style=for-the-badge&logo=googledocs&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-black?style=for-the-badge&logo=postman&logoColor=FF6C37)
![pytest](https://img.shields.io/badge/pytest-black.svg?style=for-the-badge&logo=pytest&logoColor=white)

## Description

**api_yamdb** is a REST API service for collecting user reviews on various works (films, books, music). The project follows the **«documentation-first»** principle: the **ReDoc** specification (available at `/redoc/`) serves as the technical requirement that the code strictly implements.

**The API allows you to:**

- publish, edit, and delete reviews on works;
- add, edit, and delete comments on reviews;
- rate works from 1 to 10;
- manage categories and genres (admin only);
- browse works with filtering by category, genre, and year.

**Key features:**

- JWT‑based authentication (implemented manually without Djoser);
- confirmation via email upon registration;
- role‑based permissions: `user`, `moderator`, `admin`;
- only the author, moderator, or admin can modify or delete content (`IsAuthorOrModeratorOrAdmin`);
- unauthenticated users have read‑only access to all endpoints except auth and user management;
- the `Review` model includes validation against duplicate reviews per work — the API returns a clear error message;
- cascade deletion: removing a user, work, or review deletes all related comments/reviews.

The benefit of the project is a ready‑to‑use backend for a review platform, fully tested and compliant with the public documentation.

## Local setup and launch

1. **Clone the repository**

    ```bash
    git clone https://github.com/your-username/api_yamdb.git
    cd api_yamdb
    ```

2. Create and activate a virtual environment

    ```bash
    python -m venv venv
    source venv/bin/activate   # Linux/macOS
    # or
    venv\Scripts\activate      # Windows
    ```

3. Install dependencies

    ```bash
    pip install -r requirements.txt
    ```

4. Run migrations

    ```bash
    python manage.py migrate
    ```

5. Import test data from CSV (optional)

    ```bash
    python manage.py import_csv
    ```

6. Create a superuser (admin)

    ```bash
    python manage.py createsuperuser
    ```

7. Run the server

    ```bash
    python manage.py runserver
    ```

After startup, the ReDoc documentation is available at:\
👉 `http://127.0.0.1:8000/redoc/`

## API request examples

Base URL: `http://127.0.0.1:8000/api/v1/`

### Registration and authentication

#### POST `/auth/signup/` – register a new user (email confirmation will be sent)

```json
{
  "email": "user@example.com",
  "username": "john_doe"
}
```

**Response:**

```json
{
  "email": "user@example.com",
  "username": "john_doe"
}
```

#### POST `/auth/token/` – obtain a JWT token

```json
{
  "username": "john_doe",
  "confirmation_code": "your-code-from-email"
}
```

**Response:**

```json
{
  "access": "your-jwt-token"
}
```

### Titles (Works)

#### GET `/titles/` – retrieve a list of all works (pagination, filtering by category, genre, year). Accessible without authentication

```json
{
  "count": 42,
  "next": "http://127.0.0.1:8000/api/v1/titles/?limit=10&offset=10",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "The Lord of the Rings",
      "year": 1954,
      "rating": 9,
      "description": "An epic fantasy novel",
      "genre": [
        {
          "name": "Fantasy",
          "slug": "fantasy"
        }
      ],
      "category": {
        "name": "Books",
        "slug": "books"
      }
    }
  ]
}
```

#### POST `/titles/` – create a new work (admin only)

```http
POST /api/v1/titles/
Authorization: Bearer <your_token>
Content-Type: application/json

{
  "name": "The Hobbit",
  "year": 1937,
  "description": "A fantasy novel",
  "genre": ["fantasy"],
  "category": "books"
}
```

#### PUT / PATCH / DELETE `/titles/{id}/` – admin only

### Categories and Genres

#### GET `/categories/` – list of categories (no authentication required)

#### POST `/categories/` – add a category (admin only)

````http
POST /api/v1/categories/
Authorization: Bearer <admin_token>

{
  "name": "Art",
  "slug": "art"
}
```

#### DELETE `/categories/{slug}/` – admin only.

#### GET `/genres/` – list of genres.

#### POST `/genres/` – add a genre (admin only)