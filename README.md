# AI Cargo Booking Assistant

An AI-powered cargo booking application that extracts shipment details from natural-language booking requests, validates the information, and manages bookings through a human-in-the-loop approval workflow.

Built with Python, Streamlit, Groq, and SQLite.

## Overview

The AI Cargo Booking Assistant simplifies the cargo booking process by allowing users to submit booking requests in plain English.

The application uses a Large Language Model (LLM) to extract structured shipment information from customer requests. The extracted data is then validated using Python business rules before being saved to an SQLite database.

Bookings are initially assigned a **Pending Review** status, allowing a human reviewer to approve or reject them.

The application combines AI-powered extraction with deterministic validation and human oversight to create a more reliable booking workflow.

## Key Features

- **AI-Powered Information Extraction:** Uses Groq API with `openai/gpt-oss-20b` to extract structured booking information from natural-language requests.
- **Structured JSON Output:** Uses a defined JSON schema to maintain consistent extraction results.
- **Input Validation:** Validates shipment details, including weight limits, departure dates, supported airports, cargo types, and battery information.
- **Human-in-the-Loop Workflow:** Allows reviewers to approve or reject bookings.
- **SQLite Database:** Persists booking records and their approval statuses.
- **Booking Management:** View, search, filter, approve, reject, and delete eligible bookings.
- **CSV Export:** Download individual booking details and complete booking history.
- **Logging:** Records application events and errors using Python logging.
- **Automated Testing:** Includes a pytest suite with 99 passing tests.

## Application Workflow

1. User submits a cargo booking request in natural language.
2. Groq processes the request and extracts the relevant shipment information.
3. Extracted information is checked against predefined business validation rules.
4. Invalid bookings are rejected with validation errors.
5. Valid bookings are saved to the SQLite database.
6. The booking receives a `Pending Review` status.
7. A human reviewer can approve or reject the booking.
8. Booking information and status remain available through the application.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Web application interface |
| Groq API | LLM-powered information extraction |
| GPT-OSS-20B | Language model |
| SQLite | Database and persistent storage |
| Pandas | Data handling and CSV exports |
| Pytest | Automated testing |
| Python Logging | Application logging |

## Project Structure

```text
cargo_booking/
│
├── app/
│   ├── booking.py
│   ├── extraction.py
│   ├── validation.py
│   ├── email_utils.py
│   ├── logging_config.py
│   ├── config.py
│   ├── database.py
│   └── __init__.py
│
├── tests/
│   ├── test_booking.py
│   ├── test_extraction.py
│   ├── test_logging_config.py
│   └── test_validation.py
│
├── logs/
├── main.py
├── streamlit_app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Subhash005/cargo-booking.git
cd cargo_booking
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your actual API key.

**Important:** Never commit your `.env` file or expose your API key in the repository.

### 5. Run the application

```bash
streamlit run streamlit_app.py
```

The application will open in your browser.

## Running Tests

Run the complete test suite from the project root:

```bash
python -m pytest -v
```

**Latest test results:**

- Total tests: 99
- Passed: 99
- Failed: 0

## Booking Validation

The application applies business rules before accepting a booking, including:

- Shipment weight must be greater than zero and cannot exceed 50,000 kg.
- Departure date must be in the future.
- Cargo type must belong to the supported categories.
- Origin and destination must be supported airports.
- Origin and destination cannot be the same.
- Battery information must be consistent and valid when applicable.

## Supported Booking Information

The application extracts:

- Origin
- Destination
- Cargo type
- Shipment weight
- Departure date
- Battery presence
- Battery details

Supported cargo categories:

- General Cargo
- Electronics
- Perishable Goods
- Dangerous Goods

Supported airports:

- Hyderabad (HYD)
- Frankfurt (FRA)
- Delhi (DEL)
- Mumbai (BOM)
- London Heathrow (LHR)

## Future Improvements

Potential enhancements include:

- Email notifications for booking status updates.
- More airport and cargo category support.
- Improved booking analytics and reporting.
- Integration with external cargo management systems.

## Key Learning Outcomes

This project provided practical experience in:

- Integrating LLMs into real-world applications.
- Extracting structured data from unstructured text.
- Implementing deterministic validation alongside AI extraction.
- Building human-in-the-loop AI workflows.
- Designing and integrating SQLite databases.
- Implementing error handling and application logging.
- Writing automated tests using pytest.
- Developing interactive applications using Streamlit.

---

**Author:** Subhash

**Project:** AI Cargo Booking Assistant

**Built with Python, Streamlit, Groq, and SQLite.**
