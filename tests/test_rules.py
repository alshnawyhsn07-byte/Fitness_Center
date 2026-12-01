import os
import shutil
import tempfile
import unittest
from pathlib import Path

import database.connection as connection
from database.schema import create_tables
from services.auth import create_user, login
from services.billing import pay_subscription, check_in
from services.members import add_member, set_suspended
from services.subscriptions import add_package, subscribe


class RulesTest(unittest.TestCase):
    def setUp(self):
        # Every test gets its own empty database, so the real one is never touched.
        self.folder = tempfile.mkdtemp()
        connection.DB_PATH = Path(self.folder) / "test.db"
        create_tables()
        self.member_id = add_member("Test Member", "01111111111")
        self.package_id = add_package("Monthly", 500, 30)
        self.sub_id = subscribe(self.member_id, self.package_id)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_check_in_blocked_before_payment(self):
        with self.assertRaises(ValueError):
            check_in(self.member_id)

    def test_check_in_works_after_payment(self):
        pay_subscription(self.sub_id)
        self.assertTrue(check_in(self.member_id))

    def test_second_payment_blocked(self):
        pay_subscription(self.sub_id)
        with self.assertRaises(ValueError):
            pay_subscription(self.sub_id)

    def test_check_in_twice_same_day_blocked(self):
        pay_subscription(self.sub_id)
        check_in(self.member_id)
        with self.assertRaises(ValueError):
            check_in(self.member_id)

    def test_suspended_member_blocked(self):
        pay_subscription(self.sub_id)
        set_suspended(self.member_id, True)
        with self.assertRaises(ValueError):
            check_in(self.member_id)

    def test_duplicate_phone_blocked(self):
        with self.assertRaises(ValueError):
            add_member("Someone Else", "01111111111")

    def test_subscribe_unknown_member_blocked(self):
        with self.assertRaises(ValueError):
            subscribe(9999, self.package_id)

    def test_login_rules(self):
        create_user("boss", "secret1", "manager")
        self.assertEqual(login("boss", "secret1")["role"], "manager")
        self.assertIsNone(login("boss", "wrong"))
        self.assertIsNone(login("nobody", "secret1"))

    def test_invalid_role_blocked(self):
        with self.assertRaises(ValueError):
            create_user("x", "y", "hacker")


if __name__ == "__main__":
    unittest.main()