import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from it_operations_hub.database import db

from it_operations_hub.services.asset_service import (
    ASSET_STATUSES,
    create_asset,
    get_all_assets,
    get_asset,
    update_asset,
    delete_asset,
    search_assets,
    get_asset_summary,
)


class TestAssetService(unittest.TestCase):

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

    def make_asset(
        self,
        asset_tag="IT-0001",
        status="Available",
    ):
        """Create a sample IT asset."""

        return create_asset(
            asset_tag=asset_tag,
            device_type="Laptop",
            model="Dell Latitude 5450",
            serial_number="DEMO-SN-001",
            status=status,
        )

    def test_create_asset(self):
        asset_id = self.make_asset()

        self.assertIsInstance(asset_id, int)
        self.assertGreater(asset_id, 0)

    def test_get_asset(self):
        asset_id = self.make_asset()
        asset = get_asset(asset_id)

        self.assertEqual(
            asset["asset_tag"], "IT-0001"
        )
        self.assertEqual(
            asset["device_type"], "Laptop"
        )
        self.assertEqual(
            asset["status"], "Available"
        )

    def test_get_all_assets(self):
        self.make_asset("IT-0001")
        self.make_asset("IT-0002")

        self.assertEqual(len(get_all_assets()), 2)

    def test_update_asset(self):
        asset_id = self.make_asset()

        result = update_asset(
            asset_id=asset_id,
            asset_tag="IT-0001",
            device_type="Laptop",
            model="Dell Latitude 5450",
            serial_number="DEMO-SN-001",
            assigned_to="Demo User",
            status="Assigned",
            notes="Ready for deployment",
        )

        self.assertTrue(result)

        asset = get_asset(asset_id)

        self.assertEqual(
            asset["status"], "Assigned"
        )
        self.assertEqual(
            asset["assigned_to"], "Demo User"
        )
        self.assertEqual(
            asset["notes"], "Ready for deployment"
        )

    def test_delete_asset(self):
        asset_id = self.make_asset()

        self.assertTrue(delete_asset(asset_id))
        self.assertIsNone(get_asset(asset_id))

    def test_asset_not_found(self):
        self.assertIsNone(get_asset(999))

    def test_search_assets(self):
        self.make_asset()

        create_asset(
            "IT-0002",
            "Laptop",
            "Lenovo ThinkPad T14",
        )

        results = search_assets("Dell")

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["asset_tag"], "IT-0001"
        )

    def test_search_no_results(self):
        self.make_asset()

        self.assertEqual(
            search_assets("nonexistent"), []
        )

    def test_search_empty_keyword(self):
        self.make_asset("IT-0001")
        self.make_asset("IT-0002")

        self.assertEqual(
            len(search_assets("")), 2
        )

    def test_empty_asset_tag(self):
        with self.assertRaises(ValueError):
            create_asset(
                "", "Laptop", "Dell Latitude"
            )

    def test_empty_device_type(self):
        with self.assertRaises(ValueError):
            create_asset(
                "IT-0001", "", "Dell Latitude"
            )

    def test_empty_model(self):
        with self.assertRaises(ValueError):
            create_asset(
                "IT-0001", "Laptop", ""
            )

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            self.make_asset(status="Invalid")

    def test_asset_tag_normalization(self):
        asset_id = self.make_asset("  it-0001  ")

        asset = get_asset(asset_id)

        self.assertEqual(
            asset["asset_tag"], "IT-0001"
        )

    def test_duplicate_asset_tag(self):
        self.make_asset("IT-0001")

        with self.assertRaisesRegex(
            ValueError, "Asset tag already exists"
        ):
            self.make_asset("it-0001")

        self.assertEqual(len(get_all_assets()), 1)

    def test_duplicate_asset_tag_on_update(self):
        self.make_asset("IT-0001")
        second_id = self.make_asset("IT-0002")

        with self.assertRaisesRegex(
            ValueError, "Asset tag already exists"
        ):
            update_asset(
                second_id,
                "IT-0001",
                "Laptop",
                "Test Model",
            )

        self.assertEqual(
            get_asset(second_id)["asset_tag"],
            "IT-0002",
        )

    def test_asset_summary(self):
        for index, status in enumerate(
            ASSET_STATUSES, start=1
        ):
            self.make_asset(
                f"IT-{index:04d}", status
            )

        summary = get_asset_summary()

        self.assertEqual(
            summary,
            {
                "total": 5,
                "available": 1,
                "assigned": 1,
                "returned": 1,
                "refurbishing": 1,
                "retired": 1,
            },
        )

    def test_empty_asset_summary(self):
        self.assertEqual(
            get_asset_summary(),
            {
                "total": 0,
                "available": 0,
                "assigned": 0,
                "returned": 0,
                "refurbishing": 0,
                "retired": 0,
            },
        )


if __name__ == "__main__":
    unittest.main()