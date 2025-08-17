from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from reconciliation.serializers.reconcile import ReconcileSerializer
from reconciliation.utils import (
    read_csv_to_dict,
    normalize_rows,
    reconcile
)

class ReconcileView(APIView):
    """
    API view to handle the reconciliation of two CSV files.
    """
    def post(self, request):
        """
        Handles the POST request for reconciling two CSV files.
        """
        serializer = ReconcileSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Get the uploaded files from the serializer
        source_file = serializer.validated_data['source']
        target_file = serializer.validated_data['target']

        # Read and process the CSV files
        try:
            src_headers, src_rows_raw = read_csv_to_dict(source_file)
            tgt_headers, tgt_rows_raw = read_csv_to_dict(target_file)
        except ValueError as e:
            return Response({"errors": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Normalize the data for comparison
        src_rows = normalize_rows(src_rows_raw)
        tgt_rows = normalize_rows(tgt_rows_raw)

        # Determine the ID field to use for reconciliation (assumes the first column is the ID)
        if not src_headers:
            return Response({"errors": {"id_field": "Could not infer id_field (no headers)."}}, status=400)
        id_field = src_headers[0]

        # Perform the reconciliation
        missing_in_target, missing_in_source, discrepancies = reconcile(src_rows, tgt_rows, id_field)

        # Return the reconciliation results
        return Response(
            {
                "message": "Files received successfully",
                "source_filename": source_file.name,
                "target_filename": target_file.name,
                "missing_in_target": missing_in_target,
                "missing_in_source": missing_in_source,
                "discrepancies": discrepancies
            },
            status=status.HTTP_200_OK,
        )