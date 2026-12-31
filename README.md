# Utility Bill Carbon Accounting

Estimates the emissions behind an electricity, diesel or petrol bill from a photo of it. The app, called Sapphire Greens, is a prototype for small businesses.

![A result for a sample electricity bill](docs/result.png)

## How it works

1. You upload a PNG or JPEG photo of a bill.
2. Tesseract reads the text, and the app finds the fuel and the quantity.
3. You check both values and correct them if needed.
4. The app multiplies the quantity by an emission factor and offers a PDF with the result.

Photos and reports are handled in memory and never saved on the server.

## Emission factors

| Fuel | kg CO2e | Source |
| --- | --- | --- |
| Electricity | 0.675 per kWh | [CEA CO2 Baseline Database 22.0](https://cea.nic.in/api/cdm-report-version/view-pdf/en/82), India, 2025-26 |
| Diesel | 2.66155 per litre | [UK Government conversion factors](https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2026), 2026, 100% mineral diesel |
| Petrol | 2.35372 per litre | Same UK source, 100% mineral petrol |

They are kept in `factors.json`, and each report names the one it used. The electricity factor covers CO2 only.

## Run it locally

You need Python 3.12 or later and [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html).

```bash
git clone https://github.com/bayesed-opinion/utility-bill-carbon-accounting.git
cd utility-bill-carbon-accounting
python -m venv venv
source venv/bin/activate   # venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 and try `samples/electricity-bill.png`, a made-up bill. If Tesseract is not on the system path, copy `.env.example` to `.env` and set `TESSERACT_CMD`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The test that reads the sample bill is skipped if Tesseract is not installed.

## Layout

| Path | Contents |
| --- | --- |
| `app.py` | Pages and upload checks |
| `bill.py` | Finds the fuel and quantity in the text |
| `report.py`, `factors.json` | Calculation, PDF and emission factors |

## Limitations

- Text matching can miss the reading on unusual or blurred bills. Always compare it with the bill.
- The petrol and diesel factors are for the UK. Indian fuel may differ, for example because of ethanol blending.
- The estimate covers the fuel or electricity on one bill, not a full carbon footprint.

## Licence

[MIT](LICENSE)
