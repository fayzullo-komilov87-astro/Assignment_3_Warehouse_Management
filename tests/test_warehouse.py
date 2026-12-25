import unittest
from dataclasses import FrozenInstanceError
from datetime import date, timedelta

from models import Product, StandardProduct, PerishableProduct, StockItem
from warehouse import Warehouse


class WarehouseTests(unittest.TestCase):
    def setUp(self):
        self.today = date.today()
        self.standard = StandardProduct("S-01", "Box")
        self.perishable = PerishableProduct("P-01", "Sample", self.today)
        self.warehouse = Warehouse("W-01", "Test Warehouse")
        self.warehouse.register_product(self.standard, 5)
        self.warehouse.register_product(self.perishable, 2)

    def test_product_is_abstract(self):
        with self.assertRaises(TypeError):
            Product("Test", "Test")

    def test_polymorphism(self):
        products = (self.standard, self.perishable)
        self.assertEqual(
            [product.storage_requirements() for product in products],
            ["Standard storage", "Expiry-controlled storage"],
        )
        tomorrow = self.today + timedelta(days=1)
        self.assertEqual([product.can_dispatch(tomorrow) for product in products], [True, False])

    def test_read_only_properties(self):
        item = StockItem("W-01:S-01", self.standard, 5)
        with self.assertRaises(AttributeError):
            item.quantity = -5
        with self.assertRaises(AttributeError):
            self.standard.sku = "OTHER"
        self.assertIs(item.product, self.standard)
        self.assertEqual(item.quantity, 0)

    def test_receive_and_dispatch(self):
        receipt = self.warehouse.receive("S-01", 10, self.today)
        dispatch = self.warehouse.dispatch("S-01", 3, self.today)
        self.assertEqual(receipt.balance_after, 10)
        self.assertEqual(dispatch.balance_after, 7)
        self.assertEqual(self.warehouse.quantity_of("S-01"), 7)
        self.assertEqual([m.operation for m in self.warehouse.history()], ["RECEIPT", "DISPATCH"])

    def test_unique_movement_ids(self):
        first = self.warehouse.receive("S-01", 2)
        second = self.warehouse.receive("S-01", 3)
        self.assertNotEqual(first.movement_id, second.movement_id)

    def test_frozen_movement(self):
        record = self.warehouse.receive("S-01", 1)
        with self.assertRaises(FrozenInstanceError):
            record.quantity = -1

    def test_duplicate_sku(self):
        with self.assertRaises(ValueError):
            self.warehouse.register_product(StandardProduct("S-01", "Other"))

    def test_invalid_product(self):
        with self.assertRaises(ValueError):
            StandardProduct("", "Box")
        with self.assertRaises(ValueError):
            PerishableProduct("P-02", "Other", "not a date")

    def test_invalid_reorder_level(self):
        with self.assertRaises(ValueError):
            self.warehouse.register_product(StandardProduct("S-02", "Other"), -1)

    def test_invalid_receipt_quantities(self):
        for quantity in (0, -1, 1.5, True):
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    self.warehouse.receive("S-01", quantity)
        self.assertEqual(self.warehouse.history(), ())

    def test_insufficient_stock(self):
        self.warehouse.receive("S-01", 2)
        with self.assertRaises(ValueError):
            self.warehouse.dispatch("S-01", 3)
        self.assertEqual(self.warehouse.quantity_of("S-01"), 2)
        self.assertEqual(len(self.warehouse.history()), 1)

    def test_expired_stock_rejected(self):
        self.warehouse.receive("P-01", 3, self.today)
        with self.assertRaises(ValueError):
            self.warehouse.dispatch("P-01", 1, self.today + timedelta(days=1))
        self.assertEqual(self.warehouse.quantity_of("P-01"), 3)
        self.assertEqual(len(self.warehouse.history()), 1)

    def test_dispatch_at_expiry_date(self):
        self.warehouse.receive("P-01", 3, self.today)
        result = self.warehouse.dispatch("P-01", 1, self.today)
        self.assertEqual(result.balance_after, 2)

    def test_low_stock_boundary(self):
        self.warehouse.receive("S-01", 6)
        self.warehouse.receive("P-01", 3)
        self.assertEqual(self.warehouse.low_stock(), ())
        self.warehouse.dispatch("S-01", 1)
        self.assertEqual(self.warehouse.low_stock(), ((self.standard, 5, 5),))

    def test_unknown_sku(self):
        with self.assertRaises(ValueError):
            self.warehouse.receive("UNKNOWN", 1)

    def test_invalid_dispatch_quantity(self):
        self.warehouse.receive("S-01", 2)
        with self.assertRaises(ValueError):
            self.warehouse.dispatch("S-01", 0)
        self.assertEqual(self.warehouse.quantity_of("S-01"), 2)

    def test_invalid_operation_date_keeps_state(self):
        with self.assertRaises(ValueError):
            self.warehouse.receive("S-01", 4, "bad date")
        self.assertEqual(self.warehouse.quantity_of("S-01"), 0)
        self.assertEqual(self.warehouse.history(), ())


if __name__ == "__main__":
    unittest.main()
