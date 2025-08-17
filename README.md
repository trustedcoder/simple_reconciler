# Simple Reconciler API

This is a simple Django REST Framework API that reconciles two CSV files.

## Setup and Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/trustedcoder/simple_reconciler.git
    ```

2.  **Create a virtual environment and activate it:**

    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the database migrations:**

    ```bash
    python manage.py migrate
    ```

5.  **Start the development server:**

    ```bash
    python manage.py runserver
    ```

The API will be available at `http://127.0.0.1:8000/`.

## API Endpoint

### `POST reconciliation/reconcile/`

This endpoint accepts a POST request with two CSV files, `source` and `target`, and returns the reconciliation results.

**Request Body:**

*   `source`: The source CSV file.
*   `target`: The target CSV file.

**Example Request:**

```bash
curl -X POST http://127.0.0.1:8000/reconciliation/reconcile/ \
  -F "source=@source.csv" \
  -F "target=@target.csv"
```

**Example Response:**

```json
{
    "message": "Files received successfully",
    "source_filename": "source.csv",
    "target_filename": "target.csv",
    "missing_in_target": [
        "3"
    ],
    "missing_in_source": [
        "4"
    ],
    "discrepancies": [
        {
            "id": "2",
            "differences": {
                "amount": {
                    "source": "20",
                    "target": "25"
                }
            }
        }
    ]
}
```

## Running the Tests

To run the tests, use the following command:

```bash
python manage.py test reconciliation
```
