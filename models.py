from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date


class Product(ABC):
    def __init__(self, sku, name):
        if not isinstance(sku, str) or not sku.strip():
            raise ValueError("SKU cannot be empty.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Product name cannot be empty.")
        self.__sku = sku.strip()
        self.__name = name.strip()

    @property
    def sku(self):
        return self.__sku

    @property
    def name(self):
        return self.__name

    @abstractmethod
    def storage_requirements(self):
        pass

    @abstractmethod
    def can_dispatch(self, on_date):
        pass


class StandardProduct(Product):
    def storage_requirements(self):
        return "Standard storage"

    def can_dispatch(self, on_date):
        return True


class PerishableProduct(Product):
    def __init__(self, sku, name, expiry_date):
        super().__init__(sku, name)
        if type(expiry_date) is not date:
            raise ValueError("Expiry date must be a date.")
        self.__expiry_date = expiry_date

    @property
    def expiry_date(self):
        return self.__expiry_date

    def storage_requirements(self):
        return "Expiry-controlled storage"

    def can_dispatch(self, on_date):
        return on_date <= self.__expiry_date


class StockItem:
    def __init__(self, item_id, product, reorder_level):
        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError("Stock item ID cannot be empty.")
        if not isinstance(product, Product):
            raise TypeError("Product must implement the Product contract.")
        if type(reorder_level) is not int or reorder_level < 0:
            raise ValueError("Reorder level must be a non-negative integer.")
        self.__item_id = item_id
        self.__product = product
        self.__reorder_level = reorder_level
        self.__quantity = 0

    @property
    def item_id(self):
        return self.__item_id

    @property
    def product(self):
        return self.__product

    @property
    def quantity(self):
        return self.__quantity

    @property
    def reorder_level(self):
        return self.__reorder_level

    def receive(self, quantity):
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
        self.__quantity += quantity

    def dispatch(self, quantity):
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
        if quantity > self.__quantity:
            raise ValueError("Insufficient stock.")
        self.__quantity -= quantity

    def is_low_stock(self):
        return self.__quantity <= self.__reorder_level


@dataclass(frozen=True)
class StockMovement:
    movement_id: str
    sku: str
    operation: str
    quantity: int
    occurred_on: date
    balance_after: int
