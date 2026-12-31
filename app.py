import io
import os
import uuid

import pytesseract
from dotenv import load_dotenv
from flask import Flask, render_template, request, send_file
from PIL import Image, UnidentifiedImageError

from bill import find_fuel, find_quantity, parse_number
from report import FACTORS, build_pdf, emissions

MAX_PIXELS = 40_000_000
MAX_QUANTITY = 1_000_000_000

load_dotenv()
if os.environ.get("TESSERACT_CMD"):
    pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def open_image(upload):
    """The uploaded image, or None if it is not a readable PNG or JPEG."""
    try:
        image = Image.open(upload.stream, formats=("PNG", "JPEG"))
        if image.width * image.height > MAX_PIXELS:
            return None
        image.load()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError, ValueError):
        return None
    return image


def page(status=200, **values):
    return render_template("index.html", factors=FACTORS, **values), status


@app.get("/")
def index():
    return page()


@app.post("/read")
def read_bill():
    """Read the bill in memory and ask the user to check what was found."""
    upload = request.files.get("bill")
    image = open_image(upload) if upload else None
    if image is None:
        return page(400, error="Please upload a PNG or JPEG photo of a bill.")
    try:
        text = pytesseract.image_to_string(image, timeout=30)
    except pytesseract.TesseractNotFoundError:
        return page(
            503, confirm=True, error="Text recognition is not installed. Please enter the values yourself."
        )
    except RuntimeError:
        return page(422, confirm=True, error="The bill could not be read. Please enter the values yourself.")
    fuel = find_fuel(text)
    quantity = find_quantity(text, fuel) if fuel else None
    if quantity is None:
        return page(422, confirm=True, fuel=fuel, error="No reading was found. Please enter it yourself.")
    return page(confirm=True, fuel=fuel, quantity=quantity)


def confirmed_values():
    fuel = request.form.get("fuel")
    quantity = parse_number(request.form.get("quantity", ""))
    if fuel not in FACTORS or quantity is None or quantity > MAX_QUANTITY:
        return None
    return fuel, quantity


INVALID = "Please choose the fuel and enter a quantity above zero."


@app.post("/calculate")
def calculate():
    values = confirmed_values()
    if values is None:
        return page(400, confirm=True, fuel=request.form.get("fuel"), error=INVALID)
    fuel, quantity = values
    return page(result=emissions(fuel, quantity), fuel=fuel, quantity=quantity)


@app.post("/report")
def report():
    values = confirmed_values()
    if values is None:
        return page(400, confirm=True, error=INVALID)
    report_id = str(uuid.uuid4())
    return send_file(
        io.BytesIO(build_pdf(*values, report_id)),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"carbon-estimate-{report_id}.pdf",
    )


@app.errorhandler(413)
def too_large(error):
    return page(413, error="The photo must be smaller than 10 MB.")


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
