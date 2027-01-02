#!/usr/bin/env python3
"""Build a deterministic, provenance-preserving TimeAtlas geographic ID registry."""
import argparse, csv, hashlib, json, re
from pathlib import Path
VERSION = "0.1.0"

def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def read_json_records(path):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(payload, list): records = payload
    elif isinstance(payload, dict) and isinstance(payload.get("geoBoundaries"), list): records = payload["geoBoundaries"]
    elif isinstance(payload, dict) and payload.get("boundaryID"): records = [payload]
    else: raise ValueError("geoBoundaries input must be a record, a list, or an object with geoBoundaries[]")
    if any(not isinstance(item, dict) for item in records): raise ValueError("geoBoundaries input contains a non-object record")
    return records

def normalized_headers(row):
    return {re.sub(r"[^a-z0-9]", "", key.lower()): value for key, value in row.items() if key}

def first(row, candidates):
    for candidate in candidates:
        value = row.get(candidate)
        if value is not None and str(value).strip(): return str(value).strip()
    return None

def read_iso_rows(path):
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames: raise ValueError("ISO CSV has no header")
        for raw in reader:
            row = normalized_headers(raw)
            alpha2 = first(row, ["alpha2", "alphatwo", "iso3166alpha2"])
            alpha3 = first(row, ["alpha3", "alphathree", "iso3166alpha3"])
            numeric = first(row, ["numeric", "numeric3", "countrycode", "iso3166numeric"])
            name = first(row, ["name", "countryorarea", "countryorareaname", "shortname", "officialname"])
            if not alpha3 or not re.fullmatch(r"[A-Za-z]{3}", alpha3): raise ValueError("ISO CSV row missing a valid Alpha-3 code")
            if not name: raise ValueError(f"ISO CSV row {alpha3} missing a name")
            if alpha2 and not re.fullmatch(r"[A-Za-z]{2}", alpha2): raise ValueError(f"Invalid Alpha-2 code for {alpha3}")
            if numeric and not re.fullmatch(r"\d{1,3}", numeric): raise ValueError(f"Invalid numeric code for {alpha3}")
            rows.append({"entity_id":f"iso3166-1:{alpha3.upper()}","entity_kind":"iso3166_area","name":name,
                "iso3166_1_alpha2":alpha2.upper() if alpha2 else None,"iso3166_1_alpha3":alpha3.upper(),
                "iso3166_1_numeric":numeric.zfill(3) if numeric else None,"sovereignty_assertion":False,"source":"ISO 3166-1"})
    codes=[item["iso3166_1_alpha3"] for item in rows]
    if len(codes)!=len(set(codes)): raise ValueError("Duplicate ISO Alpha-3 code in source CSV")
    return sorted(rows,key=lambda item:item["entity_id"])

def build_registry(iso_rows,boundary_rows,iso_sha256,boundary_sha256,boundary_snapshot):
    by_alpha3={item["iso3166_1_alpha3"]:item["entity_id"] for item in iso_rows}
    admin_units=[]; seen=set(); unmapped=set()
    for row in boundary_rows:
        boundary_id=str(row.get("boundaryID") or "").strip()
        if not boundary_id: raise ValueError("geoBoundaries record missing boundaryID")
        if boundary_id in seen: raise ValueError(f"Duplicate geoBoundaries boundaryID: {boundary_id}")
        seen.add(boundary_id)
        iso3=str(row.get("boundaryISO") or "").strip().upper() or None
        parent=by_alpha3.get(iso3) if iso3 else None
        if iso3 and not parent: unmapped.add(iso3)
        admin_units.append({"admin_unit_id":f"geoboundaries:{boundary_id}","source_id":boundary_id,"source":"geoBoundaries",
            "source_snapshot":boundary_snapshot,"country_entity_id":parent,"source_country_code":iso3,
            "admin_level_source":str(row.get("boundaryType") or "").strip() or None,
            "name_source":str(row.get("boundaryName") or "").strip() or None,
            "boundary_year_represented":row.get("boundaryYearRepresented"),
            "source_url":row.get("gjDownloadURL") or row.get("simplifiedGeometryGeoJSON"),"source_record":row})
    admin_units.sort(key=lambda item:item["admin_unit_id"])
    return {"registry_schema_version":"1.0.0","generator":{"name":"TimeAtlas geographic ID registry builder","version":VERSION},
        "identity_policy":{"iso3166_entity_id":"iso3166-1:<ALPHA-3>","admin_unit_id":"geoboundaries:<boundaryID>",
            "name_matching":"disabled","sovereignty_inference":"disabled","unmapped_source_codes":"retained without guessed parent links"},
        "sources":{"iso3166_1":{"standard":"ISO 3166-1","sha256":iso_sha256},
            "geoboundaries":{"product":"gbOpen","snapshot":boundary_snapshot,"sha256":boundary_sha256}},
        "iso3166_entities":iso_rows,"administrative_units":admin_units,
        "quality":{"iso_entity_count":len(iso_rows),"administrative_unit_count":len(admin_units),
            "unmapped_geoBoundaries_iso3":sorted(unmapped),"duplicate_boundary_id_count":0,
            "name_based_matches_performed":0,"sovereignty_claims_inferred":0}}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso-csv",required=True,type=Path); parser.add_argument("--geoboundaries-json",required=True,type=Path)
    parser.add_argument("--snapshot",required=True); parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    iso=read_iso_rows(args.iso_csv); boundaries=read_json_records(args.geoboundaries_json)
    result=build_registry(iso,boundaries,sha256(args.iso_csv),sha256(args.geoboundaries_json),args.snapshot)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["quality"],ensure_ascii=False,indent=2))
if __name__=="__main__": main()
