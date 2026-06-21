# API for YaMDb

![Python](https://img.shields.io/badge/python-black?style=for-the-badge&logo=python&logoColor=ffdd54)
![Django](https://img.shields.io/badge/django-black.svg?style=for-the-badge&logo=django&logoColor=3CB371)
![DRF](https://img.shields.io/badge/DRF-black?style=for-the-badge&logo=django&logoColor=red)
![JWT](https://img.shields.io/badge/JWT-black?style=for-the-badge&logo=jsonwebtokens&logoColor=white)

![Pydantic](https://img.shields.io/badge/Pydantic-black?style=for-the-badge&logo=Pydantic&logoColor=E92063)
![Rich](https://img.shields.io/badge/Rich-black.svg?style=for-the-badge&logoColor=orange)
![Git](https://img.shields.io/badge/git-black.svg?style=for-the-badge&logo=git&logoColor=orange)
![Flake8](https://img.shields.io/badge/Flake8-black.svg?style=for-the-badge&logo=python&logoColor=blue)

![pytest](https://img.shields.io/badge/pytest-black.svg?style=for-the-badge&logo=pytest&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-black?style=for-the-badge&logo=postman&logoColor=FF6C37)
![Swagger](https://img.shields.io/badge/Swagger-black?style=for-the-badge&logo=swagger&logoColor=85EA2D)
![OpenAPI Initiative](https://img.shields.io/badge/OpenAPI-black?style=for-the-badge&logo=openapiinitiative&logoColor=white)
![Redoc](https://img.shields.io/badge/Redoc-black?style=for-the-badge&logo=googledocs&logoColor=white)

## Description

**api_yamdb** is a REST API service for collecting user reviews on various titles (films, books, music). The project follows the **«documentation-first»** principle: the **ReDoc** specification (available at `/redoc/`) serves as the technical requirement that the code strictly implements.

**The API allows you to:**

- publish, edit, and delete reviews on titles;
- add, edit, and delete comments on reviews;
- rate titles from 1 to 10;
- manage categories and genres (admin only);
- browse titles with filtering by category, genre, and year.

**Key features:**

- JWT‑based authentication (implemented manually without Djoser);
- confirmation via email upon registration;
- role‑based permissions: `user`, `moderator`, `admin`;
- only the author, moderator, or admin can modify or delete content (`IsAuthorOrModeratorOrAdmin`);
- unauthenticated users have read‑only access to all endpoints except auth and user management;
- the `Review` model includes validation against duplicate reviews per title — the API returns a clear error message;
- cascade deletion: removing a user, title, or review deletes all related comments/reviews.

The benefit of the project is a ready‑to‑use backend for a review platform, fully tested and compliant with the public documentation.

## Local setup and launch

1. **Clone the repository**

    ```bash
    git clone https://github.com/your-username/api_yamdb.git
    cd api_yamdb
    ```

2. **Create and activate a virtual environment**

    ```bash
    python -m venv venv
    source venv/bin/activate   # Linux/macOS
    # or
    venv\Scripts\activate      # Windows
    ```

3. **Install dependencies**

    ```bash
    pip install -r requirements.txt
    ```

4. **Run migrations**

    ```bash
    python manage.py migrate
    ```

5. **Import test data from CSV (optional)**

    ```bash
    python manage.py import_csv
    ```

6. **Create a superuser (admin)**

    ```bash
    python manage.py createsuperuser
    ```

7. **Run the server**

    ```bash
    python manage.py runserver
    ```

**After startup, the ReDoc documentation is available at:**\
 `http://127.0.0.1:8000/redoc/`

## API request examples

Base URL: `http://127.0.0.1:8000/api/v1/`

### Registration and authentication

**POST `/auth/signup/` – register a new user (email confirmation will be sent)**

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

**POST `/auth/token/` – obtain a JWT token**

```json
{
  "username": "john_doe",
  "confirmation_code": "your-code-from-email"
}
```

**Response:**

```json
{
  "token": "your-jwt-token"
}
```

### Titles (Works)

**GET `/titles/` – retrieve a list of all works (pagination, filtering by category, genre, year). Accessible without authentication**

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

**POST `/titles/` – create a new work (admin only)**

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

**PATCH / DELETE `/titles/{id}/` – admin only**

### Categories and Genres**

**GET `/categories/` – list of categories (no authentication required)**

**POST `/categories/` – add a category (admin only)**

```http
POST /api/v1/categories/
Authorization: Bearer <admin_token>

{
  "name": "Art",
  "slug": "art"
}
```

**DELETE `/categories/{slug}/` – admin only**

**GET `/genres/` – list of genres**

**POST `/genres/` – add a genre (admin only)**

### Reviews

**GET `/titles/{title_id}/reviews/` – list of reviews for a work (no authentication required)**

**POST `/titles/{title_id}/reviews/` – add a review (authentication required)**

```http
POST /api/v1/titles/1/reviews/
Authorization: Bearer <token>

{
  "text": "Great movie!",
  "score": 10
}
```

**Error when trying to review the same work twice:**

```json
{
  "non_field_errors": ["You have already reviewed this work."]
}
```

**PUT / PATCH / DELETE `/titles/{title_id}/reviews/{id}/` – only the author, moderator, or admin can modify or delete**

### Comments

**GET `/titles/{title_id}/reviews/{review_id}/comments/` – list of comments**

**POST `/titles/{title_id}/reviews/{review_id}/comments/` – add a comment (authentication required)**

```http
POST /api/v1/titles/1/reviews/5/comments/
Authorization: Bearer <token>

{
  "text": "I agree with this review!"
}
```

### Users

**GET `/users/` – list of all users**

**POST `/users/` – create a new user (admin only)**

```http
POST /api/v1/users/
Authorization: Bearer <admin_token>

{
  "username": "new_user",
  "email": "new@example.com",
  "first_name": "string",
  "last_name": "sring",
  "bio": "string",
  "role": "moderator"
}
```

**GET / PATCH / DELETE `/users/{username}/` – admin only**

**GET `/users/me/` – retrieve current user profile (authentication required)**

**PATCH `/users/me/` – update current user profile**

```http
PATCH /api/v1/users/me/
Authorization: Bearer <token>

{
  "first_name": "John",
  "last_name": "Doe",
  "bio": "I love movies"
}
```

### Database schema

**The project uses the following models:**

- `User` – custom user model with roles (user, moderator, admin).
- `Category` – title categories (Books, Films, Music, etc.).
- `Genre` – titles genres (Fantasy, Rock, Art-house, etc.).
- `Title` – tile with `name`, `year`, `category`, `genres`.
- `Review` – reviews with `text`, `score` (1-10), `author`, `title`.
- `Comment` – comments on reviews.

**Cascade deletion rules:**

- Deleting a `User` → deletes all their `Reviews` and `Comments`.
- Deleting a `Title` → deletes all `Reviews` and their `Comments`.
- Deleting a `Review` → deletes all its `Comments`.
- Deleting a `Category` → does not delete related `Titles` (only nullifies).
- Deleting a `Genre` → does not delete related `Titles` (only removes the relationship)

### Import CSV data

The project includes a custom management command to import test data from CSV files located in `static/data/`.

**Run the command:**

```bash
python manage.py import_csv
```

**The command imports data from:**

- users.csv
- category.csv
- genre.csv
- titles.csv
- review.csv
- comments.csv

It handles duplicates and missing fields gracefully, logging any errors encountered.

## Running tests

```bash
python manage.py test tests/
```

All endpoints, models, and permissions are covered by tests provided by Yandex.Practicum.

## Postman collection

A Postman collection with all API requests is available in the `/postman_collection/` directory. Import it into Postman to test the API endpoints.

## Team & Contacts

[Team Lead / Developer # 1: Egor Shashkun](https://github.com/nexordon) – Models and API for titles, categories, genres, CSV import. \
[Developer #2: Ivan Zhilyaev](https://github.com/Ivan-Zhilyaev) – Authentication, users, permissions, JWT, email confirmation. \
[Developer #3: Idrisov Aidar](https://github.com/djidrisovas) – Reviews, comments, rating system.

---
@YandexPracticum student's, «API for YaMDb» course.
