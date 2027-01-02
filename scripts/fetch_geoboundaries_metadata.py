#!/usr/bin/env python3
"""Archive a reproducible snapshot of the public geoBoundaries gbOpen metadata API."""
import argparse, hashlib, json, urllib.request
from datetime import datetime, timezone
from pathlib import Path
API_URL = "https://www.geoboundaries.org/api/current/gbOpen/ALL/ALL/"
TOOL_VERSION = "1.0.1"

def validate_payload(payload):
    if isinstance(payload, dict) and isinstance(payload.get("geoBoundaries"), list):
        records = payload["geoBoundaries"]
    elif isinstance(payload, list):
        records = payload
    else:
        raise ValueError("API response must be a JSON list or an object containing geoBoundaries[]")
    if not records: raise ValueError("API response contains no boundary records")
    seen = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict): raise ValueError(f"Record {index} is not a JSON object")
        boundary_id = str(record.get("boundaryID") or "").strip()
        if not boundary_id: raise ValueError(f"Record {index} is missing boundaryID")
        if boundary_id in seen: raise ValueError(f"Duplicate boundaryID: {boundary_id}")
        seen.add(boundary_id)
    return records

def fetch_snapshot(output_path, manifest_path, snapshot_label, timeout=60, opener=None, now=None):
    if not snapshot_label or not snapshot_label.strip():
        raise ValueError("snapshot_label must be a non-empty explicit label")
    if opener is None: opener = urllib.request.urlopen
    request = urllib.request.Request(API_URL, headers={"User-Agent":"TimeAtlas-geographic-metadata-archiver/1.0"})
    with opener(request, timeout=timeout) as response:
        status = getattr(response, "status", 200)
        if status != 200: raise RuntimeError(f"geoBoundaries API returned HTTP {status}")
        raw = response.read()
        headers = response.headers
    try: payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"geoBoundaries API returned invalid UTF-8 JSON: {exc}") from exc
    records = validate_payload(payload)
    retrieved = now or datetime.now(timezone.utc)
    if retrieved.tzinfo is None: raise ValueError("now must be timezone-aware")
    manifest = {
        "manifest_schema_version":"1.0.0",
        "archiver":{"name":"TimeAtlas geoBoundaries metadata archiver","version":TOOL_VERSION},
        "snapshot_label":snapshot_label.strip(),"api_url":API_URL,"api_is_mutable":True,
        "retrieved_at_utc":retrieved.astimezone(timezone.utc).isoformat().replace("+00:00","Z"),
        "http_status":status,"http_etag":headers.get("ETag"),"http_last_modified":headers.get("Last-Modified"),
        "response_sha256":hashlib.sha256(raw).hexdigest(),"record_count":len(records),
        "unique_boundary_id_count":len({record["boundaryID"] for record in records}),
        "provider_release_values":sorted({str(record.get("release") or record.get("releaseVersion")).strip()
            for record in records if record.get("release") or record.get("releaseVersion")}),
        "notes":"The API path uses 'current'; this manifest pins the retrieved response bytes, not a future API response."
    }
    output_path, manifest_path = Path(output_path), Path(manifest_path)
    output_path.parent.mkdir(parents=True,exist_ok=True); manifest_path.parent.mkdir(parents=True,exist_ok=True)
    output_tmp=output_path.with_name(output_path.name+".tmp")
    manifest_tmp=manifest_path.with_name(manifest_path.name+".tmp")
    try:
        output_tmp.write_bytes(raw)
        manifest_tmp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        output_tmp.replace(output_path); manifest_tmp.replace(manifest_path)
    finally:
        output_tmp.unlink(missing_ok=True); manifest_tmp.unlink(missing_ok=True)
    return manifest

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-label",required=True)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--manifest",required=True,type=Path)
    parser.add_argument("--timeout",type=int,default=60)
    args=parser.parse_args()
    print(json.dumps(fetch_snapshot(args.output,args.manifest,args.snapshot_label,args.timeout),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
