from contextlib import closing

from it_operations_hub.database.db import get_connection


def create_article(title, category, content):
    """Create a new knowledge base article."""

    if not title.strip():
        raise ValueError("Article title cannot be empty.")

    if not category.strip():
        raise ValueError("Article category cannot be empty.")

    if not content.strip():
        raise ValueError("Article content cannot be empty.")

    with closing(get_connection()) as conn, conn:
        cursor = conn.execute(
            """
            INSERT INTO knowledge_articles
                (title, category, content)
            VALUES (?, ?, ?)
            """,
            (title.strip(), category.strip(), content.strip()),
        )

        return cursor.lastrowid


def get_all_articles():
    """Retrieve all knowledge base articles."""

    with closing(get_connection()) as conn:
        rows = conn.execute(
            """
            SELECT * FROM knowledge_articles
            ORDER BY updated_at DESC, id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def get_article(article_id):
    """Retrieve a single article by ID."""

    with closing(get_connection()) as conn:
        row = conn.execute(
            """
            SELECT * FROM knowledge_articles
            WHERE id = ?
            """,
            (article_id,),
        ).fetchone()

        return dict(row) if row else None


def update_article(article_id, title, category, content):
    """Update an existing knowledge base article."""

    if not title.strip():
        raise ValueError("Article title cannot be empty.")

    if not category.strip():
        raise ValueError("Article category cannot be empty.")

    if not content.strip():
        raise ValueError("Article content cannot be empty.")

    with closing(get_connection()) as conn, conn:
        cursor = conn.execute(
            """
            UPDATE knowledge_articles
            SET title = ?,
                category = ?,
                content = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                title.strip(),
                category.strip(),
                content.strip(),
                article_id,
            ),
        )

        return cursor.rowcount > 0


def delete_article(article_id):
    """Delete a knowledge base article."""

    with closing(get_connection()) as conn, conn:
        cursor = conn.execute(
            """
            DELETE FROM knowledge_articles
            WHERE id = ?
            """,
            (article_id,),
        )

        return cursor.rowcount > 0


def search_articles(keyword):
    """Search articles by title, category or content."""

    keyword = keyword.strip()

    if not keyword:
        return get_all_articles()

    search_term = f"%{keyword}%"

    with closing(get_connection()) as conn:
        rows = conn.execute(
            """
            SELECT * FROM knowledge_articles
            WHERE title LIKE ?
               OR category LIKE ?
               OR content LIKE ?
            ORDER BY updated_at DESC, id DESC
            """,
            (search_term, search_term, search_term),
        ).fetchall()

        return [dict(row) for row in rows]