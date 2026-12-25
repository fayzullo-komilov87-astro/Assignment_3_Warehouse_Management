import argparse
from datetime import date, timedelta

from models import StandardProduct, PerishableProduct
from warehouse import Warehouse


def sample_warehouse():
    today = date.today()
    warehouse = Warehouse("WH-01", "Sample Warehouse")
    products = (
        (StandardProduct("STD-001", "Cardboard box"), 50, 5),
        (PerishableProduct("PER-001", "Chilled sample A", today + timedelta(days=30)), 20, 5),
        (PerishableProduct("PER-002", "Expired sample B", today - timedelta(days=1)), 5, 2),
    )
    for product, quantity, reorder_level in products:
        warehouse.register_product(product, reorder_level)
        warehouse.receive(product.sku, quantity, today)
    return warehouse


def print_inventory(rows):
    if not rows:
        print("No matching products.")
        return

    today = date.today()
    print(f"{'SKU':<10} {'Product':<22} {'Qty':>5} {'Low at':>6}  {'Storage':<26} Dispatch")
    for product, quantity, reorder_level in rows:
        status = "Allowed" if product.can_dispatch(today) else "Blocked"
        print(
            f"{product.sku:<10} {product.name:<22} {quantity:>5} {reorder_level:>6}  "
            f"{product.storage_requirements():<26} {status}"
        )


def print_history(warehouse):
    records = warehouse.history()
    if not records:
        print("No stock movements.")
        return

    print(f"{'Movement ID':<15} {'Date':<12} {'SKU':<10} {'Operation':<12} {'Qty':>5} {'Balance':>8}")
    for movement in records:
        print(
            f"{movement.movement_id:<15} {movement.occurred_on.isoformat():<12} "
            f"{movement.sku:<10} {movement.operation:<12} {movement.quantity:>5} "
            f"{movement.balance_after:>8}"
        )


def print_movement(movement):
    print(
        f"{movement.operation} successful: {movement.quantity} units of "
        f"{movement.sku}; stock balance is {movement.balance_after}."
    )


def console(warehouse):
    while True:
        print(f"\n=== {warehouse.name} ===")
        print("1. View inventory")
        print("2. Receive stock")
        print("3. Dispatch stock")
        print("4. Low-stock report")
        print("5. Movement history")
        print("0. Exit")

        try:
            choice = input("Select an option: ").strip()
            if choice == "1":
                print_inventory(warehouse.stock_report())
            elif choice in ("2", "3"):
                sku = input("Product SKU: ").strip().upper()
                quantity = int(input("Quantity: "))
                if choice == "2":
                    movement = warehouse.receive(sku, quantity)
                else:
                    movement = warehouse.dispatch(sku, quantity)
                print_movement(movement)
            elif choice == "4":
                print_inventory(warehouse.low_stock())
            elif choice == "5":
                print_history(warehouse)
            elif choice == "0":
                print("Goodbye!")
                return
            else:
                print("Error: Invalid menu option.")
        except ValueError as error:
            print(f"Error: {error}")
        except EOFError:
            print("\nGoodbye!")
            return


def demo(warehouse):
    print("=== Initial Inventory ===")
    print_inventory(warehouse.stock_report())

    print("\n=== Receive and Dispatch ===")
    print_movement(warehouse.receive("STD-001", 10))
    print_movement(warehouse.dispatch("STD-001", 15))
    print_movement(warehouse.dispatch("PER-001", 17))

    try:
        warehouse.dispatch("PER-002", 1)
    except ValueError as error:
        print(f"Error: {error}")

    print("\n=== Low-stock Report ===")
    print_inventory(warehouse.low_stock())

    print("\n=== Stock Movement History ===")
    print_history(warehouse)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    warehouse = sample_warehouse()

    if args.demo:
        demo(warehouse)
    else:
        console(warehouse)


if __name__ == "__main__":
    main()
