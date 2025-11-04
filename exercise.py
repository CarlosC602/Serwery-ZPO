from typing import Optional
import re


class Product:
    def __init__(self, name: str, price: float):
        if not re.fullmatch(r'[a-zA-Z]+\d{2,3}', name):
            raise ValueError(f"Invalid product name: {name}")
        self.name = name
        self.price = price

    def __eq__(self, prod: 'Product') -> bool:
        return self.name == prod.name and self.price == prod.price

    def __hash__(self):
        return hash((self.name, self.price))

class TooManyProductsFoundError(Exception):
    pass

class ListServer:
    def __init__(self, prods: list['Product'], n: int = 3):
        self.products = prods
        self.n_max_returned_entries = n

    def get_entries(self, n_letters: int) -> list['Product']:
        filtered = [
            prod for prod in self.products if len(prod.name) >= n_letters and re.match(r'^[a-zA-Z]{' + str(n_letters) + r'}\d{2,3}$', prod.name)
        ]
        if len(filtered) > self.n_max_returned_entries:
            raise TooManyProductsFoundError("Too many products found matching the search criteria.")
        return sorted(filtered, key=lambda p: p.price)

class MapServer:
    def __init__(self, prods: list['Product'], n: int = 3):
        self.products = {prod.name: prod for prod in prods}
        self.n_max_returned_entries = n

    def get_entries(self, n_letters: int) -> list['Product']:
        filtered = [
            prod for prod in self.products.values() if len(prod.name) >= n_letters and re.match(r'^[a-zA-Z]{' + str(n_letters) + r'}\d{2,3}$', prod.name)
        ]
        if len(filtered) > self.n_max_returned_entries:
            raise TooManyProductsFoundError("Too many products found matching the search criteria.")
        return sorted(filtered, key=lambda p: p.price)

class Client:
    def __init__(self, server: 'ListServer | MapServer'):
        self.server = server

    def get_total_price(self, n_letters: Optional[int] = 1) -> Optional[float]:
        try:
            products = self.server.get_entries(n_letters)
            if not products:
                return None
            total_price = sum(prod.price for prod in products)
            return total_price
        except TooManyProductsFoundError:
            return None

if __name__ == "__main__":
    try:
        p1 = Product("AB12", 5.0)
        p2 = Product("X123", 2.5)
        p3 = Product("AB12", 5.0) 
        print(p1 == p3)  
    except ValueError as e:
        print(f"Error creating product: {e}")
    products = [Product('AB12', 2.0), Product('AB123', 3.0), Product('X234', 4.5)]
    server = ListServer(products, n=2)
    client = Client(server)
    print(client.get_total_price(2))  # Powinno dać sumę cen produktów pasujących do kryterium (AB12 i AB123)
    try:
        print(client.get_total_price(1))  # Tylko X234 pasuje
    except TooManyProductsFoundError:
        print("Too many products found!")