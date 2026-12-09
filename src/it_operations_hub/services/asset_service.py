import sqlite3

from contextlib import closing

from it_operations_hub.database.db import get_connection


ASSET_STATUSES = (
    "Available",
    "Assigned",
    "Returned",
    "Refurbishing",
    "Retired",
)


def validate_asset(asset_tag, device_type, model, status):
    """Validate required asset information."""

    if not asset_tag.strip():
        raise ValueError("Asset tag cannot be empty.")

    if not device_type.strip():
        raise ValueError("Device type cannot be empty.")

    if not model.strip():
        raise ValueError("Device model cannot be empty.")

    if status not in ASSET_STATUSES:
        raise ValueError("Invalid asset status.")


def create_asset(
    asset_tag,
    device_type,
    model,
    serial_number="",
    assigned_to="",
    status="Available",
    notes="",
):
    """Create a new IT asset."""

    validate_asset(
        asset_tag, device_type, model, status
    )

    try:
        with closing(get_connection()) as conn, conn:

            cursor = conn.execute(
                """
                INSERT INTO assets (
                    asset_tag,
                    device_type,
                    model,
                    serial_number,
                    assigned_to,
                    status,
                    notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    asset_tag.strip().upper(),
                    device_type.strip(),
                    model.strip(),
                    serial_number.strip(),
                    assigned_to.strip(),
                    status,
                    notes.strip(),
                ),
            )

            return cursor.lastrowid

    except sqlite3.IntegrityError as error:

        if "UNIQUE constraint failed: assets.asset_tag" in str(error):
            raise ValueError(
                "Asset tag already exists."
            ) from error

        raise


def get_all_assets():
    """Retrieve all IT assets."""

    with closing(get_connection()) as conn:

        rows = conn.execute(
            """
            SELECT * FROM assets
            ORDER BY updated_at DESC, id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


def get_asset(asset_id):
    """Retrieve an asset by its ID."""

    with closing(get_connection()) as conn:

        row = conn.execute(
            """
            SELECT * FROM assets
            WHERE id = ?
            """,
            (asset_id,),
        ).fetchone()

        return dict(row) if row else None


def update_asset(
    asset_id,
    asset_tag,
    device_type,
    model,
    serial_number="",
    assigned_to="",
    status="Available",
    notes="",
):
    """Update an existing IT asset."""

    validate_asset(
        asset_tag, device_type, model, status
    )

    try:
        with closing(get_connection()) as conn, conn:

            cursor = conn.execute(
                """
                UPDATE assets
                SET asset_tag = ?,
                    device_type = ?,
                    model = ?,
                    serial_number = ?,
                    assigned_to = ?,
                    status = ?,
                    notes = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    asset_tag.strip().upper(),
                    device_type.strip(),
                    model.strip(),
                    serial_number.strip(),
                    assigned_to.strip(),
                    status,
                    notes.strip(),
                    asset_id,
                ),
            )

            return cursor.rowcount > 0

    except sqlite3.IntegrityError as error:

        if "UNIQUE constraint failed: assets.asset_tag" in str(error):
            raise ValueError(
                "Asset tag already exists."
            ) from error

        raise


def delete_asset(asset_id):
    """Delete an IT asset."""

    with closing(get_connection()) as conn, conn:

        cursor = conn.execute(
            """
            DELETE FROM assets
            WHERE id = ?
            """,
            (asset_id,),
        )

        return cursor.rowcount > 0


def search_assets(keyword):
    """Search assets using a keyword."""

    keyword = keyword.strip()

    if not keyword:
        return get_all_assets()

    search_term = f"%{keyword}%"

    with closing(get_connection()) as conn:

        rows = conn.execute(
            """
            SELECT * FROM assets
            WHERE asset_tag LIKE ?
               OR device_type LIKE ?
               OR model LIKE ?
               OR serial_number LIKE ?
               OR assigned_to LIKE ?
               OR status LIKE ?
               OR notes LIKE ?
            ORDER BY updated_at DESC, id DESC
            """,
            (search_term,) * 7,
        ).fetchall()

        return [dict(row) for row in rows]


def get_asset_summary():
    """Return asset counts grouped by status."""

    summary = {
        "total": 0,
        "available": 0,
        "assigned": 0,
        "returned": 0,
        "refurbishing": 0,
        "retired": 0,
    }

    with closing(get_connection()) as conn:

        rows = conn.execute(
            """
            SELECT status, COUNT(*) AS count
            FROM assets
            GROUP BY status
            """
        ).fetchall()

        for row in rows:

            status = row["status"].lower()
            count = row["count"]

            summary[status] = count
            summary["total"] += count

    return summary