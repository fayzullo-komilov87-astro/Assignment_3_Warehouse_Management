# Assignment 3: Warehouse Inventory Management System

Fundamentals of Object-Oriented Programming — System / Application: Practical Use

## Application topic

This Python console application models a small warehouse that stores standard and perishable products. It registers products, receives inventory, dispatches inventory, displays stock levels and low-stock warnings, and records the history of stock movements. Perishable items have an expiry date and cannot be dispatched after that date. The sample data demonstrates how objects work together and how different product types implement the same contract differently.

The project is an educational, in-memory model, not an actual warehouse or food-safety system. It requires no database or external libraries.

## Classes, responsibilities, properties and methods

| Class | Responsibility | Key properties | Key methods |
| --- | --- | --- | --- |
| Product (abstract) | Define the common product contract | sku, name | storage_requirements(), can_dispatch(on_date) |
| StandardProduct | Represent a non-expiring product | inherited sku, name | storage_requirements(), can_dispatch(on_date) |
| PerishableProduct | Represent a product with an expiry date | inherited sku, name; expiry_date | storage_requirements(), can_dispatch(on_date) |
| StockItem | Manage the quantity and low-stock threshold of one registered product | item_id, product, quantity, reorder_level | receive(quantity), dispatch(quantity), is_low_stock() |
| StockMovement | Record one successful inventory operation | movement_id, sku, operation, quantity, occurred_on, balance_after | generated constructor; immutable record, not responsible for changing inventory |
| Warehouse | Coordinate product registration, stock changes and stock history | warehouse_id, name; internal stock items and movements | register_product(), receive(), dispatch(), stock_report(), low_stock(), history(), quantity_of() |

The domain classes are separate from the console interface in main.py. Each class focuses on one responsibility. For example, a StockItem validates and updates stock quantities, whereas a Warehouse coordinates operations and records their results. StockMovement is a record, so it deliberately has no state-changing domain methods.

## Constructors, objects and identifiers

Product constructors require a unique SKU and a non-empty name. The PerishableProduct constructor additionally requires an expiry date. A StockItem is created with a product reference and a non-negative reorder level; its starting stock is zero. Warehouse construction requires an identifier and name. The StockMovement constructor requires the ID and details of a valid completed operation.

The sample run creates a Warehouse and several products, registers them, and receives some stock. Every product has a distinct SKU within the warehouse. Each StockItem has an ID formed from the warehouse ID and SKU. Movement IDs are generated sequentially within the warehouse, using its ID as a prefix.

## Relationships between classes

| Relationship | Type | Implementation and reason |
| --- | --- | --- |
| StandardProduct → Product | Inheritance (is-a) | A standard product is a product and implements the common product contract. |
| PerishableProduct → Product | Inheritance (is-a) | A perishable product is also a product, with an additional expiry-date property and different dispatch behavior. |
| Warehouse → StockItem | Composition (one-to-many) | A Warehouse creates and owns its internal StockItem collection when products are registered. Those records are managed as part of the Warehouse. |
| StockItem → Product | Aggregation / object reference | StockItem receives and stores an existing Product object through its constructor. Products can exist independently of a warehouse stock record. |
| Warehouse → StockMovement | Composition (one-to-many) | The Warehouse creates immutable movement records after successful operations and stores them in its history. |
| StockMovement → Product | ID-based association | The movement stores the product SKU instead of copying the entire Product; registration enforces unique SKUs in the warehouse. |
| Warehouse.register_product(product) | Method parameter / dependency | The caller supplies an existing Product object, so the warehouse accepts any subclass of Product without constructing it itself. |

### Class diagram

```mermaid
classDiagram
    Product <|-- StandardProduct
    Product <|-- PerishableProduct
    Warehouse "1" *-- "0..*" StockItem : owns
    StockItem "0..*" o-- "1" Product : refers to
    Warehouse "1" *-- "0..*" StockMovement : records
    StockMovement ..> Product : SKU
    class Product {
      <<abstract>>
      +sku
      +name
      +storage_requirements()
      +can_dispatch(on_date)
    }
    class StandardProduct
    class PerishableProduct {
      +expiry_date
    }
    class StockItem {
      +item_id
      +quantity
      +reorder_level
      +receive(quantity)
      +dispatch(quantity)
      +is_low_stock()
    }
    class Warehouse {
      +warehouse_id
      +name
      +register_product(product, reorder_level)
      +receive(sku, quantity)
      +dispatch(sku, quantity)
      +stock_report()
      +low_stock()
      +history()
    }
    class StockMovement {
      +movement_id
      +sku
      +operation
      +quantity
      +occurred_on
      +balance_after
    }
```

## Four OOP principles

### 1. Encapsulation

StockItem uses name-mangled private attributes such as `__quantity` and exposes quantity through a read-only property. Stock can only be increased or decreased using validated methods, which reject zero or negative quantities and prevent stock from becoming negative. Warehouse keeps its stock collection and movement list private. Stock reports and histories are exposed as tuples rather than the mutable internal collections. Product identity and expiry date are read-only properties, and movement records are frozen dataclass objects.

### 2. Inheritance

StandardProduct and PerishableProduct inherit from the abstract Product class. Both represent a valid is-a relationship because both specialized objects are products. The warehouse itself does not inherit from Product; it has stock items, so a composition relationship is used instead.

### 3. Polymorphism

The console inventory report calls `product.storage_requirements()` on each Product without checking its subclass. StandardProduct returns "Standard storage", while PerishableProduct returns "Expiry-controlled storage".

Warehouse.dispatch() calls `item.product.can_dispatch(on_date)` through the same product contract. StandardProduct permits dispatch regardless of date, whereas PerishableProduct checks whether the date is on or before its expiry date. No type-specific conditional is needed in the Warehouse.

### 4. Abstraction

Product inherits from Python's ABC and declares `storage_requirements()` and `can_dispatch()` using the abstractmethod decorator. An ordinary Product cannot be instantiated directly. Concrete subclasses must provide these methods, allowing Warehouse to use the product contract without knowing its implementation details.

## Rules and assumptions

- SKUs must be unique within this warehouse, and the same SKU cannot be registered twice.
- Receipt and dispatch quantities are positive whole numbers; stock cannot become negative.
- On the expiry date, dispatch is allowed in this educational model; after it, dispatch is rejected. This is a simplified project rule, not a real-world expiry recommendation.
- Stock can be recorded even if the item is expired, so such inventory remains visible; it is not eligible for dispatch after expiry.
- Low stock means the current quantity is less than or equal to the reorder level.
- Successful stock changes create a movement record; unsuccessful operations create no record.
- Each program run uses fresh in-memory sample data. Data is not persisted after exit.

## Running the application

Requires Python 3.10 or later; no additional packages are needed.

Open a terminal in the project root and run:

```bash
python main.py
```

On Windows, `py main.py` is an alternative.

Run an automatic demonstration (no manual input needed):

```bash
python main.py --demo
```

Run the automated unit tests:

```bash
python -m unittest discover -s tests -v
```

### Example workflow

The warehouse starts with three sample products: a standard box (STD-001, 50 units), a non-expired perishable item (PER-001, 20 units), and an expired sample item (PER-002, 5 units).

1. View inventory (option 1) to see all stock and storage types.
2. Receive 10 units of STD-001 (option 2); its quantity becomes 60.
3. Dispatch 15 units of STD-001 (option 3); its quantity becomes 45.
4. Dispatch 17 units of PER-001; 3 units remain and the item appears in the low-stock report.
5. Attempt to dispatch PER-002; the operation is rejected as expired.
6. View the movement history (option 5) to see successful stock operations.
7. Exit (option 0).

## Git workflow

The repository contains the main branch and feature branches for the object model and console application. The main branch includes the full implementation, documentation and tests.

To publish the project, create a new empty GitHub repository, enter the extracted project directory, set the remote URL and push main and both feature branches.

```bash
git remote add origin https://github.com/YOUR_USERNAME/Assignment_3_Warehouse_Management.git
git push -u origin main
git push origin oop-model console-application
```

Submit only the URL of the published repository in the Moodle assignment field.

## AI use

ChatGPT was used to help select the topic, design classes and their relationships, draft the Python implementation and tests, and write this README. The code and the examples of the OOP principles should be reviewed and understood before submission.
