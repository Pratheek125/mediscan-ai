# 🩺 MediScan AI

**Explainable AI-Based Multilingual Medical Report Understanding and Longitudinal Health Monitoring System**

Upload a lab report PDF and MediScan AI extracts the test values, flags the ones
outside their reference range, explains them in plain language, and can translate
and read the explanation aloud in six languages. Each report is saved, so you can
follow a patient's values over time.

![Dashboard after analyzing the bundled sample report](docs/images/dashboard.png)
*The dashboard after analyzing the bundled sample report.*

> [!WARNING]
> This is an academic project, not a medical device. Do not use it for diagnosis
> or treatment decisions. Its models are trained on **synthetic** data and are not
> clinically validated.

## Features

- **PDF reading:** uses the PDF's own text, rebuilding table rows from their position on the page, and falls back to OCR for scanned pages
- **Parameter extraction:** recognizes 58 lab parameters covering blood count, diabetes, lipid, kidney, liver, thyroid, iron and vitamin tests
- **Range check:** marks each value Low, Normal or High with a severity, using the report's own reference interval when one is found
- **Pattern detection:** Logistic Regression, SVM and Random Forest vote on an overall pattern, with a confidence score averaged across all three
- **Explanation:** lists the values that deviate most from their range
- **Languages:** English, Kannada, Hindi, Tamil, Telugu and Malayalam, as text and audio
- **Patient history:** saved reports with a trend chart for each parameter
- **Sharing:** downloadable PDF report, and optional WhatsApp Desktop delivery on Windows

## How it works

```mermaid
flowchart LR
    A[Lab report PDF] --> B{Has text?}
    B -->|yes| C[PyMuPDF<br/>text + table rows]
    B -->|no, scanned| D[OpenCV + Tesseract<br/>OCR]
    C --> E[Parser<br/>values, units, ranges]
    D --> E
    E --> F[Range check<br/>status + severity]
    F --> G[ML ensemble<br/>LogReg · SVM · Random Forest]
    F --> H[Plain-language summary]
    G --> H
    H --> I[Translation + audio]
    H --> J[PDF report / WhatsApp]
    H --> K[(SQLite<br/>patient history)]
```

## Tech stack

| Area | Tools |
|---|---|
| Interface | Streamlit, Plotly |
| PDF and OCR | PyMuPDF, OpenCV, Tesseract (`pytesseract`) |
| Data | pandas, NumPy, SQLite |
| Machine learning | scikit-learn |
| Translation and audio | deep-translator (Google Translate), gTTS |
| Reports and sharing | ReportLab, pywhatkit, PyAutoGUI |
| CI | GitHub Actions, flake8 |

## Getting started

**You need** Python 3.10 or 3.11, and
[Tesseract OCR](https://tesseract-ocr.github.io/tessdoc/Installation.html) if you
want to read scanned PDFs. If Tesseract is not on your PATH, set
`pytesseract.pytesseract.tesseract_cmd` in `ocr/engine.py`.

**Windows, one step:** run `run_app.bat`. It creates the environment, installs the
packages and starts the app.

**Windows, manually:**

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run ui\app.py
```

**macOS / Linux** (WhatsApp delivery is Windows only):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run ui/app.py
```

## Try it

1. Open **Upload & Analyze** and enter any patient name.
2. Upload `demo/sample_medical_report.pdf` and click **Analyze Report**.
3. Look through the **Parameters** and **AI Insights** tabs.
4. Create translations and audio in **Translate & Voice**, or a PDF in **Report & Share**.
5. Open **Patient History** to see trends. Analyze a second report under the same name to get a line.
6. Open **Model Evaluation** to compare the three models.

To check extraction on a report from the command line:

```bash
python test_real_report.py demo/sample_medical_report.pdf
```

## Privacy

- Uploaded reports, generated files and patient history are stored **unencrypted on your computer**, in `outputs/` and `patient_data/mediscan.db`. Both are git-ignored.
- **Translation and audio send the explanation text to Google**, including the flagged test names. They only run when you click their buttons, and they need internet access.
- WhatsApp delivery sends the report through WhatsApp to the number you enter.

## Model evaluation

The models are trained on 1,800 generated samples across seven patterns (normal,
anemia-like, inflammatory, metabolic, lipid, renal and thyroid), with 25% held out
for testing. The **Model Evaluation** page shows accuracy, precision, recall, F1 and
confusion matrices.

High scores there are expected, because the test data comes from the same generator
as the training data. They show that the pipeline works, not how it would perform on
real patients.

## Project structure

```
ui/            Streamlit dashboard and WhatsApp delivery
ocr/           PDF text extraction and OCR
parser/        finds parameters, units and reference ranges
ml_engine/     model training, prediction and explanation
ml_model/      report type detection and earlier rule-based analysis
patient_data/  SQLite history and trends
translator/    translation into six languages
tts/           audio generation
utils/         PDF report export
dataset/       reference range tables
demo/          sample report
```

## Known limitations

- The three models can disagree, as they do on the sample report. The pattern with the highest average probability then wins, and the lower confidence reflects the disagreement.
- Reports that cover several conditions are forced into a single pattern.
- Table reconstruction is tuned to one four-column lab layout, so other layouts may extract less.
- Reference ranges are not adjusted for age or sex unless the report prints its own.
- Automated tests cover only the ensemble vote (`python -m pytest tests`), not the parser.

## WhatsApp test scripts

`test_whatsapp.py` and `test_whatsapp_attachment.py` read the recipient from the
`TEST_PHONE` environment variable. Set `WHATSAPP_PATH` if WhatsApp Desktop is not in
its default location.
