# JSON Tokenization Engine

A web application that tokenizes JSON keys, reconstructs the original JSON structure, and displays statistics about the processed data.

## What This Application Does

This application accepts JSON input through either:

* JSON file upload
* Direct JSON text input

The application then:

1. Reads the JSON data
2. Replaces JSON keys with generated tokens
3. Creates a token map
4. Generates tokenized JSON data
5. Reconstructs the original JSON using the token map
6. Verifies that the reconstructed JSON matches the original JSON
7. Displays statistics about the processed data
8. Allows downloading generated outputs

---

## Features

### JSON Input

* Paste JSON directly into the application
* Upload `.json` files

### Recursive Processing

* Supports nested JSON objects
* Supports nested arrays
* Processes JSON structures recursively

### Tokenization

* Generates reusable tokens for JSON keys
* Creates a token map
* Produces tokenized JSON output

### Reconstruction

* Decodes tokenized JSON back into its original structure
* Performs integrity verification

### Statistics

Displays:

* Original JSON size
* Tokenized JSON size
* Size difference
* Compression ratio
* Number of unique tokens
* Total key occurrences
* Total leaf values
* JSON depth

### Downloads

Generated outputs can be downloaded as JSON files:

* Token Map
* Encoded JSON
* Decoded JSON

### Large JSON Handling

Large outputs are displayed using preview rendering to help maintain browser responsiveness.

---

## Technology Stack

### Language

* Python 3.14

### Framework

* Streamlit

### Libraries Used

* json
* time
* re
* typing
* streamlit

---

## Project Structure

```text
JSON-TOKENIZER/
│
├── app.py
├── tokenizer.py
├── decoder.py
├── statistics.py
├── utils.py
├── requirements.txt
├── README.md
├── render.yaml
└── .gitignore
```

---

## How It Works

### Example Input

```json
{
  "name": "Kasyap",
  "age": 21
}
```

### Example Token Map

```json
{
  "T1": "name",
  "T2": "age"
}
```

### Example Encoded JSON

```json
{
  "T1": "Kasyap",
  "T2": 21
}
```

### Verification

The application compares:

* Original JSON
* Decoded JSON

If both structures are identical, verification succeeds.

---

## Testing Performed

The application has been tested with:

* JSON file uploads
* Direct JSON text input
* Invalid JSON input
* Nested JSON structures
* Unicode content
* Large JSON files
* Token map generation
* JSON reconstruction
* Download generation

---

## Running Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

Default address:

```text
http://localhost:8501
```

---

## Limitations

* Tokenization is applied to JSON keys, not JSON values.
* Tokenization does not guarantee smaller output for every JSON input.
* Small JSON inputs may become larger because the token map introduces additional data.
* File picker appearance depends on the user's browser and operating system.
* The application does not use a database.
* The application does not provide user accounts or authentication.

---

## Purpose

This project was built to explore JSON processing, recursive traversal, key tokenization, reconstruction, integrity verification, and statistical analysis using Python and Streamlit.
