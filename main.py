"""Startet die Benutzeroberfläche (CLI) für den Best-Buy-Store."""
import os

import products
import promotions
import store


class StoreMenu:
    """Stellt die Menü-Benutzeroberfläche für einen Store bereit."""

    WIDTH = 92

    def __init__(self, store_obj):
        """Speichert den Store als Zustand des Menüs."""
        self.store = store_obj
        self.running = True

    @staticmethod
    def clear_screen():
        """Leert das Terminal, damit die aktuelle Ansicht oben steht."""
        os.system("cls" if os.name == "nt" else "clear")

    def header(self, title):
        """Zeichnet den Bildschirm-Titel, damit klar ist, wo man sich befindet."""
        self.clear_screen()
        line = "=" * self.WIDTH
        print(line)
        print(f"  Best Buy  |  {title}")
        print(line)

    def wait_for_menu(self):
        """Wartet, bevor es zurück ins Hauptmenü geht."""
        input("\nEnter drücken, um zum Hauptmenü zurückzukehren...")

    @staticmethod
    def line_total(product, quantity):
        """Preis einer Warenkorb-Zeile inklusive Aktion."""
        if product.promotion:
            return product.promotion.apply_promotion(product, quantity)
        return product.price * quantity

    @staticmethod
    def format_price(value):
        """Formatiert Preise einheitlich mit Euro-Zeichen."""
        number = float(value)
        if number.is_integer():
            return f"{int(number)} €"
        return f"{number:.2f} €"

    @staticmethod
    def stock_label(product):
        """Bestandstext für die Tabelle."""
        if isinstance(product, products.NonStockedProduct):
            return "unbegrenzt"
        if product.quantity == 0:
            return "ausverkauft"
        return str(product.quantity)

    @staticmethod
    def promo_label(product):
        """Aktion oder Gedankenstrich, wenn keine gesetzt ist."""
        if product.promotion:
            return product.promotion.name
        return "—"

    @staticmethod
    def availability_label(product):
        """Zusätzliche Verfügbarkeit (Limit, digital, ausverkauft)."""
        if isinstance(product, products.LimitedProduct):
            return f"max. {product.maximum} / Bestellung"
        if isinstance(product, products.NonStockedProduct):
            return "kein Lagerartikel"
        if product.quantity == 0:
            return "nicht vorrätig"
        return "—"

    def print_product_table(self, product_list):
        """Gibt Produkte als Tabelle mit allen kaufrelevanten Details aus."""
        header = (
            f"{'Nr':<4}{'Produkt':<28}{'Preis':>10}  "
            f"{'Bestand':<14}{'Aktion':<22}{'Verfügbarkeit'}"
        )
        print()
        print(header)
        print("-" * self.WIDTH)
        for index, product in enumerate(product_list, start=1):
            print(
                f"{index:<4}{product.name:<28}{self.format_price(product.price):>10}  "
                f"{self.stock_label(product):<14}"
                f"{self.promo_label(product):<22}"
                f"{self.availability_label(product)}"
            )
        print("-" * self.WIDTH)

    def print_cart(self, shopping_list):
        """Zeigt den aktuellen Warenkorb während der Bestellung."""
        print("\nWarenkorb")
        print("-" * 24)
        if not shopping_list:
            print("  (noch leer)")
            return

        subtotal = 0.0
        for product, quantity in store.Store.combine_shopping_list(shopping_list):
            line_total = self.line_total(product, quantity)
            subtotal += line_total
            print(
                f"  {quantity}x {product.name:<28} "
                f"{self.format_price(line_total):>10}"
            )
        print("-" * 24)
        print(f"  Zwischensumme: {self.format_price(subtotal)}")

    def display_menu(self):
        """Gibt das Hauptmenü aus."""
        self.header("Hauptmenü")
        print(
            """
  1. Alle Produkte im Store auflisten
  2. Gesamtmenge im Store anzeigen
  3. Bestellung aufgeben
  4. Beenden
"""
        )

    def list_products(self):
        """Listet alle aktiven Produkte in einer Tabelle."""
        self.header("Produktliste")
        self.print_product_table(self.store.all_products)
        self.wait_for_menu()

    def show_total(self):
        """Zeigt die Gesamtzahl aller Artikel im Store."""
        self.header("Lagerbestand")
        print(f"\nInsgesamt {self.store.total_quantity} Artikel im Store.")
        self.wait_for_menu()

    def make_order(self):
        """Lässt den Benutzer Produkte auswählen und bestellen."""
        active = self.store.all_products
        shopping_list = []
        message = ""

        while True:
            self.header("Bestellung")
            self.print_product_table(active)
            self.print_cart(shopping_list)
            if message:
                print(f"\n{message}")
                message = ""
            print("\nEnter ohne Nummer = Bestellung abschließen")
            choice = input("Produktnummer: ").strip()
            if choice == "":
                break

            amount = input("Menge: ").strip()
            if amount == "":
                message = "Keine Menge angegeben — Artikel nicht hinzugefügt."
                continue

            try:
                product = active[int(choice) - 1]
                quantity = int(amount)
                if quantity <= 0:
                    raise ValueError
                shopping_list.append((product, quantity))
                shopping_list = store.Store.combine_shopping_list(shopping_list)
                total_qty = next(
                    qty for item, qty in shopping_list if item is product
                )
                message = (
                    f"{quantity}x {product.name} hinzugefügt "
                    f"(insgesamt {total_qty} im Warenkorb)."
                )
            except (ValueError, IndexError):
                message = "Ungültige Produktnummer oder Menge."

        if not shopping_list:
            self.header("Bestellung")
            print("\nKeine Artikel ausgewählt. Bestellung abgebrochen.")
            self.wait_for_menu()
            return

        self.header("Bestellung")
        self.print_cart(shopping_list)
        try:
            total = self.store.order(shopping_list)
            print("\nBestellung aufgegeben!")
            print(f"Gesamtbetrag: {self.format_price(total)}")
        except ValueError as exc:
            print(f"\nFehler bei der Bestellung: {exc}")
        self.wait_for_menu()

    def quit(self):
        """Beendet die Menüschleife."""
        self.header("Tschüss")
        print("\nDanke für deinen Einkauf!")
        self.running = False

    def run(self):
        """Hauptschleife: zeigt das Menü und reagiert auf die Eingabe."""
        error = ""
        while self.running:
            self.display_menu()
            if error:
                print(error)
                error = ""
            choice = input("Bitte wähle eine Nummer: ").strip()

            if choice == "1":
                self.list_products()
            elif choice == "2":
                self.show_total()
            elif choice == "3":
                self.make_order()
            elif choice == "4":
                self.quit()
            else:
                error = "Ungültige Auswahl! Bitte 1, 2, 3 oder 4 eingeben.\n"


def main():
    """Erstellt den Standard-Store und startet das Menü."""
    product_list = [
        products.Product("MacBook Air M2", price=1450, quantity=100),
        products.Product("Bose QuietComfort Earbuds", price=250, quantity=500),
        products.Product("Google Pixel 7", price=500, quantity=250),
        products.NonStockedProduct("Windows License", price=125),
        products.LimitedProduct("Shipping", price=10, quantity=250, maximum=1),
    ]

    second_half_price = promotions.SecondHalfPrice("Second Half price!")
    third_one_free = promotions.ThirdOneFree("Third One Free!")
    thirty_percent = promotions.PercentDiscount("30% off!", percent=30)

    product_list[0].promotion = second_half_price
    product_list[1].promotion = third_one_free
    product_list[3].promotion = thirty_percent
    best_buy = store.Store(product_list)
    menu = StoreMenu(best_buy)
    menu.run()


if __name__ == "__main__":
    main()
