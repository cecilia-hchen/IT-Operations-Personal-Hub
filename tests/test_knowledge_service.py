import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from it_operations_hub.database import db

from it_operations_hub.services.knowledge_service import (
    create_article,
    get_all_articles,
    get_article,
    update_article,
    delete_article,
    search_articles,
)


class TestKnowledgeService(unittest.TestCase):

    def setUp(self):
        """Create an isolated temporary database."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        data_dir = Path(self.temp_dir.name)
        db_path = data_dir / "test_hub.db"

        data_dir_patch = patch.object(
            db, "DATA_DIR", data_dir
        )
        db_path_patch = patch.object(
            db, "DB_PATH", db_path
        )

        data_dir_patch.start()
        self.addCleanup(data_dir_patch.stop)

        db_path_patch.start()
        self.addCleanup(db_path_patch.stop)

        db.initialize_database()

    def make_article(self):
        """Create a sample article for testing."""

        return create_article(
            "Troubleshoot VPN",
            "Networking",
            "Check connectivity and authentication.",
        )

    def test_create_article(self):
        article_id = self.make_article()

        self.assertIsInstance(article_id, int)
        self.assertGreater(article_id, 0)

    def test_get_article(self):
        article_id = self.make_article()
        article = get_article(article_id)

        self.assertEqual(
            article["title"], "Troubleshoot VPN"
        )
        self.assertEqual(
            article["category"], "Networking"
        )

    def test_get_all_articles(self):
        self.make_article()
        self.make_article()

        articles = get_all_articles()

        self.assertEqual(len(articles), 2)

    def test_update_article(self):
        article_id = self.make_article()

        result = update_article(
            article_id,
            "Updated VPN Guide",
            "Networking",
            "Check DNS and VPN configuration.",
        )

        self.assertTrue(result)

        article = get_article(article_id)

        self.assertEqual(
            article["title"], "Updated VPN Guide"
        )
        self.assertEqual(
            article["content"],
            "Check DNS and VPN configuration.",
        )

    def test_delete_article(self):
        article_id = self.make_article()

        result = delete_article(article_id)

        self.assertTrue(result)
        self.assertIsNone(get_article(article_id))

    def test_search_articles(self):
        self.make_article()

        create_article(
            "Intune Sync",
            "Endpoint Management",
            "Trigger device synchronization.",
        )

        results = search_articles("VPN")

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["title"], "Troubleshoot VPN"
        )

    def test_search_no_results(self):
        self.make_article()

        results = search_articles("nonexistent")

        self.assertEqual(results, [])

    def test_search_empty_keyword(self):
        self.make_article()

        results = search_articles("")

        self.assertEqual(len(results), 1)

    def test_empty_title(self):
        with self.assertRaises(ValueError):
            create_article(
                "", "Networking", "Test content"
            )

    def test_empty_category(self):
        with self.assertRaises(ValueError):
            create_article(
                "VPN Guide", "", "Test content"
            )

    def test_empty_content(self):
        with self.assertRaises(ValueError):
            create_article(
                "VPN Guide", "Networking", ""
            )

    def test_article_not_found(self):
        self.assertIsNone(get_article(999))


if __name__ == "__main__":
    unittest.main()