import os
import unittest

os.environ["DATABASE_URL"] = "sqlite:///test_example.db"

from core.database import Base, get_all_user_ids, init_db, db_session, engine
from modules.todo import models as todo_models
from modules.investment import models as investment_models
from modules.quote import models as quote_models
from modules.card import models as card_models
from modules.example import models as db


init_db()


class ExampleModuleModelTest(unittest.TestCase):
    def setUp(self):
        Base.metadata.create_all(bind=engine)
        session = db_session()
        try:
            session.query(db.ExampleItem).delete()
            session.commit()
        finally:
            session.close()

    def tearDown(self):
        db_session.remove()
        engine.dispose()
        if os.path.exists("test_example.db"):
            try:
                os.remove("test_example.db")
            except PermissionError:
                pass

    def test_add_list_delete_example_item(self):
        item_id = db.add_example_item("example-user", "測試標題", "測試備註")
        items = db.list_example_items("example-user")

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "測試標題")
        self.assertTrue(db.delete_example_item("example-user", item_id))
        self.assertEqual(db.list_example_items("example-user"), [])

    def test_items_are_isolated_by_user(self):
        db.add_example_item("user-a", "A")
        db.add_example_item("user-b", "B")

        items_a = db.list_example_items("user-a")
        items_b = db.list_example_items("user-b")

        self.assertEqual([item.title for item in items_a], ["A"])
        self.assertEqual([item.title for item in items_b], ["B"])

    def test_platform_user_list_includes_module_users(self):
        db.add_example_item("example-only-user", "Example")

        self.assertIn("example-only-user", get_all_user_ids())


if __name__ == "__main__":
    unittest.main()
