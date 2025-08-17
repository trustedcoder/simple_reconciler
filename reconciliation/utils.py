import csv
import io
from dateutil import parser as dateparser
import re
from decimal import Decimal, InvalidOperation


def normalize_value(value, *, case_insensitive=True, strip_whitespace=True):
    """Normalize a single value by stripping whitespace, converting to lowercase, and attempting to parse dates and numbers."""
    if value is None:
        return None
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="ignore")
    if strip_whitespace and isinstance(value, str):
        value = value.strip()
    if isinstance(value, str) and value == "":
        return ""

    # Attempt to parse the value as a date or number
    if is_date_string(value):
        try:
            dt = dateparser.parse(value)
            if dt.year and 1 <= dt.month <= 12:
                return dt.date().isoformat()
        except Exception:
            pass

    if isinstance(value, str):
        try:
            num_value = value.replace(",", "")
            if is_number(num_value):
                return format(Decimal(num_value))
        except (InvalidOperation, AttributeError):
            pass

    if isinstance(value, str) and case_insensitive:
        return value.lower()
    return value

def read_csv_to_dict(file_obj):
    """Read a CSV file into a list of dictionaries."""
    content = file_obj.read()
    if isinstance(content, bytes):
        content = content.decode("utf-8", errors="ignore")
    buf = io.StringIO(content)
    reader = csv.DictReader(buf)
    if reader.fieldnames is None:
        raise ValueError("CSV file has no header row.")
    headers = [h.strip() for h in reader.fieldnames]
    rows = [{h.strip(): (v if v is not None else "") for h, v in row.items()} for row in reader]
    return headers, rows

def normalize_rows(rows, *, case_insensitive=True, strip_whitespace=True, date_fields=None, numeric_fields=None):
    """Normalize all values in a list of dictionaries."""
    date_fields = set(date_fields or [])
    numeric_fields = set(numeric_fields or [])
    normalized_rows = []
    for r in rows:
        new_row = {}
        for k, v in r.items():
            if k in date_fields:
                try:
                    val = dateparser.parse(v).date().isoformat() if v else ""
                except Exception:
                    val = v
            elif k in numeric_fields:
                try:
                    val = str(Decimal(v.replace(",", "")).normalize()) if v else ""
                except Exception:
                    val = v
            else:
                val = normalize_value(v, case_insensitive=case_insensitive, strip_whitespace=strip_whitespace)
            new_row[k] = val
        normalized_rows.append(new_row)
    return normalized_rows

def is_number(s):
    """Check if a string can be converted to a float."""
    try:
        float(s)
        return True
    except ValueError:
        return False

def is_date_string(value):
    """Check if a string is likely a date."""
    if not isinstance(value, str) or not value.strip():
        return False
    s = value.strip()
    if s.isdigit():
        return False
    if not re.search(r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4}|[a-zA-Z]{3,}", s):
        return False
    try:
        dt = dateparser.parse(s)
        if dt and 1000 <= dt.year <= 2100 and 1 <= dt.month <= 12:
            return True
    except Exception:
        pass
    return False

def index_rows(rows, id_field=None):
    """Index a list of dictionaries by a specified ID field."""
    if not rows:
        return {}, id_field
    if not id_field:
        id_field = list(rows[0].keys())[0]
    index = {}
    for r in rows:
        key = r.get(id_field)
        if key in index:
            raise ValueError(f"Duplicate key '{key}' found for id_field '{id_field}'.")
        index[key] = r
    return index, id_field

def reconcile(source_rows, target_rows, id_field):
    """Reconcile two lists of dictionaries based on a common ID field."""
    src_index, _ = index_rows(source_rows, id_field)
    tgt_index, _ = index_rows(target_rows, id_field)

    src_keys = set(src_index.keys())
    tgt_keys = set(tgt_index.keys())

    # Find records that are in one file but not the other
    missing_in_target = sorted(src_keys - tgt_keys)
    missing_in_source = sorted(tgt_keys - src_keys)

    # Find records that are in both files but have different values
    discrepancies = []
    common_keys = src_keys & tgt_keys
    if source_rows and target_rows:
        compare_fields = sorted(set(source_rows[0].keys()) | set(target_rows[0].keys()) - {id_field})
        for k in sorted(common_keys):
            s = src_index[k]
            t = tgt_index[k]
            diffs = {}
            for f in compare_fields:
                sv = s.get(f, "")
                tv = t.get(f, "")
                if sv != tv:
                    diffs[f] = {"source": sv, "target": tv}
            if diffs:
                discrepancies.append({"id": k, "differences": diffs})

    return missing_in_target, missing_in_source, discrepancies