import csv
import io
from dateutil import parser as dateparser
import re
from decimal import Decimal, InvalidOperation


def normalize_value(value, *, case_insensitive=True, strip_whitespace=True):
    if value is None:
        return None
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="ignore")
    if strip_whitespace and isinstance(value, str):
        value = value.strip()
    if isinstance(value, str) and value == "":
        return ""

    # Try date parsing
    if is_date_string(value):
        if isinstance(value, str):
            try:
                dt = dateparser.parse(value)
                if dt.year and 1 <= dt.month <= 12:
                    return dt.date().isoformat()
            except Exception:
                pass

    # Try numeric normalization
    if isinstance(value, str):
        try:
            num_value = value.replace(",", "")
            if is_number(num_value):
                d = Decimal(num_value)
                return format(d)
        except (InvalidOperation, AttributeError):
            pass

    if isinstance(value, str) and case_insensitive:
        return value.lower()
    return value

def read_csv_to_dict(file_obj):
    content = file_obj.read()
    if isinstance(content, bytes):
        content = content.decode("utf-8", errors="ignore")
    buf = io.StringIO(content)
    reader = csv.DictReader(buf)
    if reader.fieldnames is None:
        raise ValueError("CSV file has no header row.")
    headers = [h.strip() for h in reader.fieldnames]
    rows = []
    for row in reader:
        clean = {h.strip(): (v if v is not None else "") for h, v in row.items()}
        rows.append(clean)
    return headers, rows

def normalize_rows(rows, *, case_insensitive=True, strip_whitespace=True, date_fields=None, numeric_fields=None):
    date_fields = set(date_fields or [])
    numeric_fields = set(numeric_fields or [])
    out = []
    for r in rows:
        newr = {}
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
            newr[k] = val
        out.append(newr)
    return out

def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False

def is_date_string(value):
    if not isinstance(value, str) or value.strip() == "":
        return False
    s = value.strip()

    # Reject if it's just a number (like "1", "2025")
    if s.isdigit():
        return False

    # check if the string contains at least one date-like separator or month name
    date_like = re.search(r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4}|[a-zA-Z]{3,}", s)
    if not date_like:
        return False
    try:
        dt = dateparser.parse(s)
        if dt and 1000 <= dt.year <= 2100 and 1 <= dt.month <= 12:
            return True
    except Exception:
        pass
    return False

def index_rows(rows, id_field=None):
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
    src_index, _ = index_rows(source_rows, id_field)
    tgt_index, _ = index_rows(target_rows, id_field)
    print(src_index)



    src_keys = set(src_index.keys())
    tgt_keys = set(tgt_index.keys())


    missing_in_target = sorted(src_keys - tgt_keys)
    missing_in_source = sorted(tgt_keys - src_keys)

    common = src_keys & tgt_keys

    discrepancies = []

    fields = set()
    if source_rows:
        fields.update(source_rows[0].keys())
    if target_rows:
        fields.update(target_rows[0].keys())
    fields.discard(id_field)
    compare_fields = sorted(fields)
    print(compare_fields)

    for k in sorted(common):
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