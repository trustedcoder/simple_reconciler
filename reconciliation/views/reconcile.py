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
    def post(self, request):
        serializer = ReconcileSerializer(data=request.data)
        if not serializer.is_valid():
            print(serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        # Access validated files
        source_file = serializer.validated_data['source']
        target_file = serializer.validated_data['target']

        # Read CSVs
        src_headers, src_rows_raw = read_csv_to_dict(source_file)
        tgt_headers, tgt_rows_raw = read_csv_to_dict(target_file)

        # Normalize
        src_rows = normalize_rows(
            src_rows_raw,
            date_fields=[],
            numeric_fields=[],
        )
        tgt_rows = normalize_rows(
            tgt_rows_raw,
            date_fields=[],
            numeric_fields=[],
        )

        # Determine id_field if missing
        if src_headers:
            id_field = src_headers[0]
        else:
            return Response({"errors": {"id_field": "Could not infer id_field (no headers)."}}, status=400)

        # Reconcile
        missing_in_target, missing_in_source, discrepancies = reconcile(src_rows, tgt_rows, id_field)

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