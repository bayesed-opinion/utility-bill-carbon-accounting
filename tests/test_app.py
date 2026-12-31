import io
import shutil
from pathlib import Path

import pytesseract
import pytest
from PIL import Image

import app as web

SAMPLE = Path(__file__).parents[1] / "samples" / "electricity-bill.png"


@pytest.fixture
def client():
    return web.app.test_client()


@pytest.fixture
def ocr(monkeypatch):
    """Set the text that recognition returns, so the tests do not need Tesseract."""

    def set_text(text):
        monkeypatch.setattr(web.pytesseract, "image_to_string", lambda image, timeout: text)

    return set_text


def picture(kind="PNG"):
    file = io.BytesIO()
    Image.new("RGB", (20, 20)).save(file, kind)
    file.seek(0)
    return file


def upload(client, file, name="bill.png"):
    return client.post("/read", data={"bill": (file, name)})


def test_reading_is_shown_for_checking(client, ocr):
    ocr("Electricity\nUnits: 1,234.5")
    page = upload(client, picture()).get_data(as_text=True)
    assert 'value="1234.5"' in page
    assert 'value="electricity" selected' in page
    assert "Estimated emissions" not in page


def test_no_result_without_a_reading(client, ocr):
    ocr("Electricity bill")
    response = upload(client, picture("JPEG"))
    assert response.status_code == 422
    assert "Estimated emissions" not in response.get_data(as_text=True)


@pytest.mark.parametrize("content", [b"<script>", b"\x89PNG\r\n\x1a\nbroken", b""])
def test_other_files_are_rejected(client, content):
    assert upload(client, io.BytesIO(content), "../../app.py").status_code == 400


def test_other_image_types_are_rejected(client):
    assert upload(client, picture("GIF")).status_code == 400
    assert client.post("/read").status_code == 400


def test_large_uploads_are_rejected(client):
    assert upload(client, io.BytesIO(b"0" * (10 * 1024 * 1024 + 1))).status_code == 413


def test_uploads_are_not_saved(client, ocr):
    ocr("Diesel\nVolume: 10 L")
    root = Path(web.app.root_path)
    names = {path.name for path in root.iterdir()}
    upload(client, picture(), "../kept.png")
    assert {path.name for path in root.iterdir()} == names
    assert not (root.parent / "kept.png").exists()


def test_values_can_be_typed_without_tesseract(client, monkeypatch):
    def missing(image, timeout):
        raise pytesseract.TesseractNotFoundError

    monkeypatch.setattr(web.pytesseract, "image_to_string", missing)
    response = upload(client, picture())
    assert response.status_code == 503
    assert b'name="quantity"' in response.data


@pytest.mark.parametrize(
    "fuel, expected", [("electricity", "675.00"), ("diesel", "2,661.55"), ("petrol", "2,353.72")]
)
def test_calculation_names_its_source(client, fuel, expected):
    page = client.post("/calculate", data={"fuel": fuel, "quantity": "1,000"}).get_data(as_text=True)
    assert f"{expected} kg CO2e" in page
    assert web.FACTORS[fuel]["source"] in page


@pytest.mark.parametrize("data", [{}, {"fuel": "coal", "quantity": "5"}, {"fuel": "diesel", "quantity": "0"}])
@pytest.mark.parametrize("path", ["/calculate", "/report"])
def test_bad_values_make_no_report(client, path, data):
    assert client.post(path, data=data).status_code == 400


def test_each_report_has_its_own_name(client):
    reports = [client.post("/report", data={"fuel": "diesel", "quantity": "40"}) for _ in range(2)]
    assert all(report.data.startswith(b"%PDF") for report in reports)
    names = {report.headers["Content-Disposition"] for report in reports}
    assert len(names) == 2


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="Tesseract is not installed")
def test_sample_bill_is_read(client):
    page = upload(client, SAMPLE.open("rb")).get_data(as_text=True)
    assert 'value="412.5"' in page
