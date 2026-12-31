import pytest

from bill import find_fuel, find_quantity, parse_number

ELECTRICITY = """CITY POWER DISTRIBUTION
PRES: 553240  PREV: 543210
UNITS: 1,234.5   AVG: 5631
ENERGY CHARGES : 56321.00"""


@pytest.mark.parametrize(
    "text, fuel, quantity",
    [
        (ELECTRICITY, "electricity", 1234.5),
        ("Electricity bill\nRate per unit: 7.50\nConsumption 312 kWh", "electricity", 312),
        ("Electricity\nTotal used 1,23,456 kWh", "electricity", 123456),
        ("Product: Diesel\nPrice per litre 94.27\nVolume: 45.32 L", "diesel", 45.32),
        ("HSD\nQty (Ltr) 1200", "diesel", 1200),
        ("PETROL\nRate: 104.21\n12.5 litres", "petrol", 12.5),
    ],
)
def test_reads_fuel_and_quantity(text, fuel, quantity):
    assert find_fuel(text) == fuel
    assert find_quantity(text, fuel) == quantity


@pytest.mark.parametrize("text", ["Water supply\nUnits: 20", "Petrol and Diesel station", ""])
def test_unclear_fuel_is_not_guessed(text):
    assert find_fuel(text) is None


@pytest.mark.parametrize("text", ["Electricity bill", "Electricity\nUnits: none", "Electricity\nUnits: 0"])
def test_missing_reading(text):
    assert find_quantity(text, "electricity") is None


@pytest.mark.parametrize(
    "text, value",
    [("1,234.5", 1234.5), (" 40 ", 40), ("0", None), ("-3", None), ("1e9", None), ("nan", None)],
)
def test_parse_number(text, value):
    assert parse_number(text) == value
