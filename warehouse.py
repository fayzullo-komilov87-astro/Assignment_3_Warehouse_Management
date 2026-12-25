from datetime import date

from models import Product, StockItem, StockMovement


class Warehouse:
    def __init__(self, warehouse_id, name):
        if not isinstance(warehouse_id, str) or not warehouse_id.strip():
            raise ValueError("Warehouse ID cannot be empty.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Warehouse name cannot be empty.")
        self.__warehouse_id = warehouse_id.strip()
        self.__name = name.strip()
        self.__items = {}
        self.__movements = []

    @property
    def warehouse_id(self):
        return self.__warehouse_id

    @property
    def name(self):
        return self.__name

    def register_product(self, product, reorder_level=5):
        if not isinstance(product, Product):
            raise TypeError("Product must implement the Product contract.")
        if product.sku in self.__items:
            raise ValueError("This SKU is already registered.")
        item_id = f"{self.warehouse_id}:{product.sku}"
        self.__items[product.sku] = StockItem(item_id, product, reorder_level)

    def __find_item(self, sku):
        if sku not in self.__items:
            raise ValueError("SKU not found.")
        return self.__items[sku]

    def __operation_date(self, on_date):
        if on_date is None:
            return date.today()
        if type(on_date) is not date:
            raise ValueError("Operation date must be a date.")
        return on_date

    def __record(self, item, operation, quantity, on_date):
        movement_id = f"{self.warehouse_id}-M{len(self.__movements) + 1:04d}"
        movement = StockMovement(
            movement_id, item.product.sku, operation,
            quantity, on_date, item.quantity
        )
        self.__movements.append(movement)
        return movement

    def receive(self, sku, quantity, on_date=None):
        item = self.__find_item(sku)
        operation_date = self.__operation_date(on_date)
        item.receive(quantity)
        return self.__record(item, "RECEIPT", quantity, operation_date)

    def dispatch(self, sku, quantity, on_date=None):
        item = self.__find_item(sku)
        operation_date = self.__operation_date(on_date)
        if not item.product.can_dispatch(operation_date):
            raise ValueError("Product has expired; dispatch rejected.")
        item.dispatch(quantity)
        return self.__record(item, "DISPATCH", quantity, operation_date)

    def quantity_of(self, sku):
        return self.__find_item(sku).quantity

    def stock_report(self):
        return tuple(
            (item.product, item.quantity, item.reorder_level)
            for item in self.__items.values()
        )

    def low_stock(self):
        return tuple(
            (item.product, item.quantity, item.reorder_level)
            for item in self.__items.values()
            if item.is_low_stock()
        )

    def history(self):
        return tuple(self.__movements)
