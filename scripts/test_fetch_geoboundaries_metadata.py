import hashlib, json, tempfile, unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from fetch_geoboundaries_metadata import API_URL, fetch_snapshot

class FakeResponse:
    def __init__(self,body,status=200,headers=None): self.body,self.status,self.headers=body,status,headers or {}
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def read(self): return self.body

class GeoBoundariesMetadataArchiverTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
        self.body=json.dumps([{"boundaryID":"DEU-ADM0-abc","boundaryISO":"DEU"},{"boundaryID":"DEU-ADM1-def","boundaryISO":"DEU"}],separators=(",",":")).encode()
    def tearDown(self): self.temp.cleanup()
    def run_fetch(self,body=None,status=200,headers=None):
        output=self.root/"snapshot.json"; manifest_path=self.root/"manifest.json"
        response=FakeResponse(self.body if body is None else body,status,headers)
        fixed=datetime(2027,1,2,12,0,tzinfo=timezone.utc)
        with patch("fetch_geoboundaries_metadata.urllib.request.urlopen",return_value=response) as opener:
            manifest=fetch_snapshot(output,manifest_path,"test-snapshot",opener=opener,now=fixed)
        return output,manifest_path,manifest,opener
    def test_exact_bytes_and_sha256_manifest(self):
        output,path,manifest,opener=self.run_fetch(headers={"ETag":'"abc"',"Last-Modified":"Fri, 02 Jan 2027 12:00:00 GMT"})
        self.assertEqual(output.read_bytes(),self.body)
        self.assertEqual(manifest["response_sha256"],hashlib.sha256(self.body).hexdigest())
        self.assertEqual(manifest["record_count"],2); self.assertEqual(manifest["unique_boundary_id_count"],2)
        self.assertEqual(manifest["http_etag"],'"abc"'); self.assertEqual(manifest["snapshot_label"],"test-snapshot")
        self.assertEqual(json.loads(path.read_text())["retrieved_at_utc"],"2027-01-02T12:00:00Z")
        args,kwargs=opener.call_args; self.assertEqual(args[0].full_url,API_URL); self.assertEqual(kwargs["timeout"],60)
    def test_empty_response_rejected_without_writing(self):
        response=FakeResponse(b"[]")
        with patch("fetch_geoboundaries_metadata.urllib.request.urlopen",return_value=response):
            with self.assertRaisesRegex(ValueError,"no boundary records"):
                fetch_snapshot(self.root/"x.json",self.root/"m.json","empty")
        self.assertFalse((self.root/"x.json").exists()); self.assertFalse((self.root/"m.json").exists())
    def test_duplicate_boundary_id_rejected(self):
        response=FakeResponse(b'[{"boundaryID":"dup"},{"boundaryID":"dup"}]')
        with patch("fetch_geoboundaries_metadata.urllib.request.urlopen",return_value=response):
            with self.assertRaisesRegex(ValueError,"Duplicate boundaryID"):
                fetch_snapshot(self.root/"x.json",self.root/"m.json","duplicate")
    def test_missing_boundary_id_rejected(self):
        response=FakeResponse(b'[{"boundaryISO":"DEU"}]')
        with patch("fetch_geoboundaries_metadata.urllib.request.urlopen",return_value=response):
            with self.assertRaisesRegex(ValueError,"missing boundaryID"):
                fetch_snapshot(self.root/"x.json",self.root/"m.json","missing")
    def test_invalid_json_rejected(self):
        response=FakeResponse(b"not-json")
        with patch("fetch_geoboundaries_metadata.urllib.request.urlopen",return_value=response):
            with self.assertRaisesRegex(ValueError,"invalid UTF-8 JSON"):
                fetch_snapshot(self.root/"x.json",self.root/"m.json","invalid")
    def test_http_error_rejected(self):
        response=FakeResponse(b"{}",status=503)
        with patch("fetch_geoboundaries_metadata.urllib.request.urlopen",return_value=response):
            with self.assertRaisesRegex(RuntimeError,"HTTP 503"):
                fetch_snapshot(self.root/"x.json",self.root/"m.json","error")
    def test_snapshot_label_required(self):
        with self.assertRaisesRegex(ValueError,"non-empty explicit label"):
            fetch_snapshot(self.root/"x.json",self.root/"m.json"," ")
    def test_timezone_aware_timestamp_required(self):
        response=FakeResponse(self.body)
        with patch("fetch_geoboundaries_metadata.urllib.request.urlopen",return_value=response):
            with self.assertRaisesRegex(ValueError,"timezone-aware"):
                fetch_snapshot(self.root/"x.json",self.root/"m.json","x",now=datetime(2027,1,2,12,0))
if __name__=="__main__": unittest.main()
