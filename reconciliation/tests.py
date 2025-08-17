from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from django.core.files.uploadedfile import SimpleUploadedFile
import csv
import io

def create_csv_file(file_name, fieldnames, data):
    """Helper function to create an in-memory CSV file for testing."""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)
    output.seek(0)
    return SimpleUploadedFile(file_name, output.getvalue().encode("utf-8"), content_type="text/csv")

class ReconcileAPITest(TestCase):
    def test_reconcile_api_post(self):
        """
        Test the reconcile API POST endpoint with sample CSV files.
        """
        # Define the data for the source and target CSV files
        fieldnames = ["id", "name", "amount", "date_created"]
        source_data = [
            {"id": 1, "name": "apple", "amount": 10, "date_created": "2023-01-01"},
            {"id": 2, "name": "banana", "amount": 20, "date_created": "2023-01-02"},
            {"id": 3, "name": "cherry", "amount": 30, "date_created": "2023-01-03"},
        ]
        target_data = [
            {"id": 1, "name": "apple", "amount": 10, "date_created": "2023-01-01"},
            {"id": 2, "name": "banana", "amount": 25, "date_created": "2023-01-02"},
            {"id": 4, "name": "date", "amount": 40, "date_created": "2023-01-04"},
        ]

        # Create in-memory CSV files
        source_file = create_csv_file("source.csv", fieldnames, source_data)
        target_file = create_csv_file("target.csv", fieldnames, target_data)

        # Make a POST request to the reconcile API
        url = reverse("reconcile")
        data = {"source": source_file, "target": target_file}
        response = self.client.post(url, data, format="multipart")

        # Assert the response status code
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Define the expected reconciliation results
        expected_response = {
            "message": "Files received successfully",
            "source_filename": "source.csv",
            "target_filename": "target.csv",
            "missing_in_target": ["3"],
            "missing_in_source": ["4"],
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

        # Assert that the response data matches the expected results
        self.assertDictEqual(response.data, expected_response)