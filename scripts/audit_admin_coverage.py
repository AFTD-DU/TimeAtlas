#!/usr/bin/env python3
"""Audit geoBoundaries gbOpen ADM3-ADM5 coverage and optional parent-ID integrity."""
import argparse
import concurrent.futures
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://www.geoboundaries.org/api/current/gbOpen"
UA = "TimeAtlas-AdminCoverageAudit/1.0 (https://github.com/AFTD-DU/TimeAtlas)"

# Global ISO-3 groups diversify QA samples; they do not define data coverage.
REGION_ISO3 = {
 '非洲': set('DZA AGO BEN BWA BFA BDI CPV CMR CAF TCD COM COD COG CIV DJI EGY GNQ ERI SWZ ETH ATF GAB GMB GHA GIN GNB KEN LSO LBR LBY MDG MWI MLI MRT MUS MYT MAR MOZ NAM NER NGA REU RWA SHN STP SEN SYC SLE SOM ZAF SSD SDN TZA TGO TUN UGA ZMB ZWE'.split()),
 '亚洲': set('AFG ARM AZE BHR BGD BTN BRN KHM CHN CYP GEO HKG IND IDN IRN IRQ ISR JPN JOR KAZ KWT KGZ LAO LBN MAC MYS MDV MNG MMR NPL PRK OMN PAK PSE PHL QAT SAU SGP KOR LKA SYR TWN TJK THA TLS TUR TKM ARE UZB VNM YEM'.split()),
 '欧洲': set('ALB AND AUT BLR BEL BIH BGR HRV CZE DNK EST FIN FRA DEU GRC HUN ISL IRL ITA XKX LVA LIE LTU LUX MLT MDA MCO MNE NLD MKD NOR POL PRT ROU RUS SMR SRB SVK SVN ESP SWE CHE UKR GBR VAT'.split()),
 '北美洲': set('ATG ABW AIA ANT BES BHS BMU BRB BLM BLZ CAN CRI CUB CUW CYM DMA DOM GLP GRD GTM HTI HND JAM KNA LCA MAF MEX MSR MTQ NIC PAN PRI SPM SXM TCA TTO USA VGB VIR'.split()),
 '南美洲': set('ARG BOL BRA CHL COL ECU GUF GUY PRY PER SUR URY VEN'.split()),
 '大洋洲': set('ASM AUS FJI GUM KIR MHL FSM MNP NRU NZL PLW PNG WSM SLB TON TUV VUT'.split()),
}

def continent_for_iso(iso3):
    code = str(iso3 or '').strip().upper()
    return next((region for region, codes in REGION_ISO3.items() if code in codes), '其他/未分类')

def select_stratified_samples(records, sample_per_region=1):
    selected = []
    for level in (3, 4, 5):
        best_by_iso = {}
        for record in records:
            if record.get('level') != level or not record.get('geojson_url'):
                continue
            code = record.get('iso3', '')
            old = best_by_iso.get(code)
            rank = (record.get('adm_unit_count', 0), record.get('boundary_id', ''))
            old_rank = (old.get('adm_unit_count', 0), old.get('boundary_id', '')) if old else None
            if old is None or rank > old_rank:
                best_by_iso[code] = record
        buckets = {}
        for record in best_by_iso.values():
            buckets.setdefault(record.get('region') or continent_for_iso(record.get('iso3')), []).append(record)
        for region in sorted(buckets):
            ordered = sorted(buckets[region], key=lambda r: (-r.get('adm_unit_count', 0), r.get('iso3', ''), r.get('boundary_id', '')))
            selected.extend(ordered[:sample_per_region])
    return selected



def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def rows(payload):
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        value = payload.get("geoBoundaries")
        return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else [payload]
    return []


def metadata(iso, level):
    found = rows(fetch_json(f"{BASE}/{iso}/ADM{level}/"))
    return found[0] if found else None


def geo_url(item):
    return str(item.get("simplifiedGeometryGeoJSON") or item.get("gjDownloadURL") or "").strip()


def spatial_parent_check(child_features, parent_features):
    """Check positive-area parent overlap using the geoBoundaries EPSG:6933 method."""
    from pyproj import Transformer
    from shapely.geometry import shape
    from shapely.ops import transform as transform_geometry
    from shapely.strtree import STRtree

    transformer = Transformer.from_crs("EPSG:4326", "EPSG:6933", always_xy=True)
    project = lambda geometry: transform_geometry(transformer.transform, geometry)
    parent_geometries = []
    invalid_parent_geometries = 0
    for feature in parent_features:
        try:
            geometry = shape(feature.get("geometry"))
            if geometry.is_empty or not geometry.is_valid:
                invalid_parent_geometries += 1
                continue
            projected = project(geometry)
            if projected.is_empty or projected.area <= 0:
                invalid_parent_geometries += 1
                continue
            parent_geometries.append(projected)
        except Exception:
            invalid_parent_geometries += 1
    result = {
        "spatial_check_method": "EPSG:6933 positive-area intersection; best parent coverage",
        "spatial_parent_geometries_valid": len(parent_geometries),
        "spatial_parent_geometries_invalid": invalid_parent_geometries,
        "spatial_child_geometries_valid": 0,
        "spatial_child_geometries_invalid": 0,
        "spatial_children_with_positive_parent_overlap": 0,
        "spatial_children_without_parent_overlap": 0,
        "spatial_children_intersecting_multiple_parents": 0,
        "spatial_mean_best_parent_coverage": None,
        "spatial_min_best_parent_coverage": None,
        "spatial_max_best_parent_coverage": None,
        "spatial_status": "no_valid_parent_geometry",
    }
    if not parent_geometries:
        return result
    tree = STRtree(parent_geometries)
    best_coverages = []
    for feature in child_features:
        try:
            geometry = shape(feature.get("geometry"))
            if geometry.is_empty or not geometry.is_valid:
                result["spatial_child_geometries_invalid"] += 1
                continue
            child = project(geometry)
            if child.is_empty or child.area <= 0:
                result["spatial_child_geometries_invalid"] += 1
                continue
            result["spatial_child_geometries_valid"] += 1
            candidate_indexes = tree.query(child)
            positive = 0
            best = 0.0
            for index in candidate_indexes:
                parent = parent_geometries[int(index)]
                intersection_area = child.intersection(parent).area
                if intersection_area > 0:
                    positive += 1
                    best = max(best, min(1.0, intersection_area / child.area))
            if positive:
                result["spatial_children_with_positive_parent_overlap"] += 1
                best_coverages.append(best)
                if positive > 1:
                    result["spatial_children_intersecting_multiple_parents"] += 1
            else:
                result["spatial_children_without_parent_overlap"] += 1
        except Exception:
            result["spatial_child_geometries_invalid"] += 1
    if best_coverages:
        result["spatial_mean_best_parent_coverage"] = sum(best_coverages) / len(best_coverages)
        result["spatial_min_best_parent_coverage"] = min(best_coverages)
        result["spatial_max_best_parent_coverage"] = max(best_coverages)
    valid = result["spatial_child_geometries_valid"]
    matched = result["spatial_children_with_positive_parent_overlap"]
    if valid == 0:
        result["spatial_status"] = "no_valid_child_geometry"
    elif matched == valid:
        result["spatial_status"] = "all_valid_children_have_parent_overlap"
    elif matched:
        result["spatial_status"] = "partial_positive_overlap"
    else:
        result["spatial_status"] = "no_positive_overlap"
    return result


def deep_check(record):
    level, iso = record["level"], record["iso3"]
    field = f"ADM{level - 1}_ID"
    result = {"parent_field": field, "parent_field_present": False,
              "child_features": 0, "features_with_parent_id": 0,
              "unique_parent_ids": 0, "parent_ids_matching_parent_layer": None,
              "unmatched_parent_ids": None, "deep_status": "not_checked", "deep_error": ""}
    try:
        child_url = record.get("geojson_url")
        if not child_url:
            raise ValueError("child GeoJSON URL missing")
        child = fetch_json(child_url)
        if not isinstance(child, dict) or child.get("type") != "FeatureCollection":
            raise ValueError("child GeoJSON is not a FeatureCollection")
        features = child.get("features")
        if not isinstance(features, list):
            raise ValueError("child GeoJSON has no valid features array")
        if any(not isinstance(feature, dict) for feature in features):
            raise ValueError("child GeoJSON contains a non-object feature")
        result["child_features"] = len(features)
        child_parent_ids = []
        for feature in features:
            props = feature.get("properties") if isinstance(feature, dict) else None
            if isinstance(props, dict) and field in props:
                result["parent_field_present"] = True
                value = str(props.get(field) or "").strip()
                if value:
                    child_parent_ids.append(value)
        result["features_with_parent_id"] = len(child_parent_ids)
        parent_meta = metadata(iso, level - 1)
        if not parent_meta or not geo_url(parent_meta):
            result["deep_status"] = "parent_layer_unavailable"
            return result
        parent = fetch_json(geo_url(parent_meta))
        if not isinstance(parent, dict) or parent.get("type") != "FeatureCollection":
            raise ValueError("parent GeoJSON is not a FeatureCollection")
        parent_features = parent.get("features")
        if not isinstance(parent_features, list):
            raise ValueError("parent GeoJSON has no valid features array")
        if any(not isinstance(feature, dict) for feature in parent_features):
            raise ValueError("parent GeoJSON contains a non-object feature")
        if not result["parent_field_present"]:
            spatial = spatial_parent_check(features, parent_features)
            result.update(spatial)
            result["deep_status"] = {
                "all_valid_children_have_parent_overlap": "spatial_parent_match",
                "partial_positive_overlap": "spatial_partial_parent_match",
                "no_positive_overlap": "spatial_no_parent_match",
                "no_valid_child_geometry": "spatial_check_unavailable",
                "no_valid_parent_geometry": "spatial_check_unavailable",
            }.get(spatial["spatial_status"], "spatial_check_unavailable")
            return result
        parent_ids = set()
        for feature in parent_features:
            props = feature.get("properties") if isinstance(feature, dict) else None
            if isinstance(props, dict) and props.get("shapeID"):
                parent_ids.add(str(props["shapeID"]).strip())
        unique_ids = set(child_parent_ids)
        matched = unique_ids & parent_ids
        unmatched = unique_ids - parent_ids
        result.update({
            "features_with_parent_id": len(child_parent_ids),
            "unique_parent_ids": len(unique_ids),
            "parent_ids_matching_parent_layer": len(matched),
            "unmatched_parent_ids": len(unmatched),
        })
        if not result["parent_field_present"]:
            result["deep_status"] = "parent_field_missing"
        elif not unique_ids:
            result["deep_status"] = "parent_ids_empty"
        elif unmatched:
            result["deep_status"] = "partial_or_no_match"
        elif len(child_parent_ids) != len(features):
            result["deep_status"] = "partial_parent_id_coverage"
        else:
            result["deep_status"] = "parent_ids_match"
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            result["deep_status"] = "parent_layer_unavailable"
            result["deep_error"] = f"HTTP 404: {exc.reason}"
        else:
            result["deep_status"] = "error"
            result["deep_error"] = f"HTTPError: {exc}"
    except Exception as exc:
        result["deep_status"] = "error"
        result["deep_error"] = f"{type(exc).__name__}: {exc}"
    return result


def metadata_diagnostics(records):
    """Summarize duplicate and incomplete metadata without hiding raw records."""
    result = {}
    for level in (3, 4, 5):
        group = [record for record in records if record.get("level") == level]
        counts = {}
        for record in group:
            iso = str(record.get("iso3") or "").strip()
            if iso:
                counts[iso] = counts.get(iso, 0) + 1
        duplicates = sorted(code for code, count in counts.items() if count > 1)
        result[str(level)] = {
            "record_count": len(group),
            "unique_iso3_count": len(counts),
            "duplicate_iso3_count": len(duplicates),
            "duplicate_iso3_codes": duplicates,
            "missing_geojson_url_records": sum(not r.get("geojson_url") for r in group),
            "missing_license_records": sum(not r.get("license") for r in group),
            "missing_boundary_id_records": sum(not r.get("boundary_id") for r in group),
        }
    return result


def render(report):
    lines = [
        "# geoBoundaries ADM3-ADM5 覆盖率审计", "",
        f"- 审计时间（UTC）：{report['generated_at']}",
        f"- 数据接口：{BASE}/ALL/ADM{{level}}/",
        f"- 模式：{'深度检查（含 GeoJSON 父级关联）' if report['deep_audit'] else '元数据检查'}",
        "- 口径：按 gbOpen 当前 API 的边界记录统计；同一 ISO 可能对应特殊地区或多个来源记录，记录数不等于主权国家数。",
        "", "## 各层级概览", "",
        "| 层级 | 边界记录 | 覆盖 ISO | 全球 ISO 总数 | 覆盖率 | 行政单元估计总数 | 缺少 GeoJSON URL | 缺少许可字段 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for level in (3, 4, 5):
        group = [r for r in report["records"] if r["level"] == level]
        total = len(report["country_codes"])
        level_ok = report["endpoint_status"].get(str(level), False)
        covered = {r["iso3"] for r in group} & set(report["country_codes"])
        rate = f"{len(covered) / total * 100:.1f}%" if total and level_ok else "N/A"
        covered_text = str(len(covered)) if level_ok and total else "N/A"
        lines.append(f"| ADM{level} | {len(group)} | {covered_text} | {total or 'N/A'} | {rate} | {sum(r['adm_unit_count'] for r in group):,} | {sum(not r['geojson_url'] for r in group)} | {sum(not r['license'] for r in group)} |")
    lines += ["", "## 当前无该层级记录的国家/地区", ""]
    for level in (3, 4, 5):
        missing = report["missing_by_level"].get(str(level))
        if missing is None:
            lines.append(f"- ADM{level}：本次接口请求失败，缺失名单无法判定")
        else:
            names = [f"{code}（{report['country_names'].get(code, code)}）" for code in missing]
            lines.append(f"- ADM{level}：{len(missing)} 个；" + ("、".join(names) if names else "无"))
    if report["deep_audit"]:
        lines += ["", "## 父级关联质量（深度检查）", "",
                  "| 层级 | 检查记录 | 父级字段存在 | ID 完全匹配 | 覆盖不完整 | 部分/无匹配 | 字段缺失 | 未文档化字段 | 父级图层不可用 | 空间匹配 | 空间部分匹配 | 空间无匹配 | 空间不可用 | 错误 |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for level in (3, 4, 5):
            group = [r for r in report["records"] if r["level"] == level]
            checked = [r for r in group if r.get("deep_status") not in ("not_checked", "not_checked_limit")]
            known = {"parent_ids_match", "partial_parent_id_coverage", "partial_or_no_match", "parent_field_missing", "parent_linkage_not_documented", "parent_layer_unavailable", "spatial_parent_match", "spatial_partial_parent_match", "spatial_no_parent_match", "spatial_check_unavailable"}
            other = sum(r.get("deep_status") not in known for r in checked)
            lines.append(f"| ADM{level} | {len(checked)} | {sum(bool(r.get('parent_field_present')) for r in checked)} | {sum(r.get('deep_status') == 'parent_ids_match' for r in checked)} | {sum(r.get('deep_status') == 'partial_parent_id_coverage' for r in checked)} | {sum(r.get('deep_status') == 'partial_or_no_match' for r in checked)} | {sum(r.get('deep_status') == 'parent_field_missing' for r in checked)} | {sum(r.get('deep_status') == 'parent_linkage_not_documented' for r in checked)} | {sum(r.get('deep_status') == 'parent_layer_unavailable' for r in checked)} | {sum(r.get('deep_status') == 'spatial_parent_match' for r in checked)} | {sum(r.get('deep_status') == 'spatial_partial_parent_match' for r in checked)} | {sum(r.get('deep_status') == 'spatial_no_parent_match' for r in checked)} | {sum(r.get('deep_status') == 'spatial_check_unavailable' for r in checked)} | {other} |")
    lines += ["", "## 审计状态", "",
              f"- 总体状态：{'完整' if report['audit_status'] == 'complete' else '不完整（部分接口请求失败）'}",
              f"- ADM0 国家目录：{'成功' if report['endpoint_status'].get('0') else '失败'}"]
    for level in (3, 4, 5):
        lines.append(f"- ADM{level} 元数据接口：{'成功' if report['endpoint_status'].get(str(level)) else '失败'}")
    if report["errors"]:
        lines += ["", "### 接口错误", ""]
        for error in report["errors"]:
            lines.append(f"- ADM{error['level']}：{error['error']}")
    lines += ["", "## 元数据质量诊断", "",
              "| 层级 | 记录数 | 唯一 ISO-3 | 重复 ISO-3 | 缺 GeoJSON URL | 缺许可 | 缺边界 ID |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    diagnostics = report.get("metadata_diagnostics", {})
    for level in (3, 4, 5):
        item = diagnostics.get(str(level), {})
        lines.append(f"| ADM{level} | {item.get('record_count', 'N/A')} | {item.get('unique_iso3_count', 'N/A')} | {item.get('duplicate_iso3_count', 'N/A')} | {item.get('missing_geojson_url_records', 'N/A')} | {item.get('missing_license_records', 'N/A')} | {item.get('missing_boundary_id_records', 'N/A')} |")
    for level in (3, 4, 5):
        codes = diagnostics.get(str(level), {}).get("duplicate_iso3_codes", [])
        if codes:
            lines.append(f"- ADM{level} 重复 ISO-3：{', '.join(codes)}")
    lines += ["", "## 国家/地区明细", "",
              "| ISO-3 | 国家/地区 | 区域 | 层级 | 单元数 | 代表年份 | 许可 | 父级字段状态 |",
              "|---|---|---|---:|---:|---:|---|---|"]
    for r in sorted(report["records"], key=lambda x: (x["level"], x["name"], x["iso3"])):
        lines.append(f"| {r['iso3']} | {r['name']} | {r.get('region', '其他/未分类')} | ADM{r['level']} | {r['adm_unit_count']:,} | {r['year'] or '—'} | {(r['license'] or '未提供').replace('|', '/')} | {r.get('deep_status', 'not_checked')} |")
    lines += ["", "## 使用限制", "",
              "- 元数据存在只代表接口登记了该层级，不代表 GeoJSON 一定可下载、可绘制或能按父级正确过滤。",
              "- 深度检查优先使用数据中可用的父级 ID；未提供标准父级 ID 时，按 EPSG:6933 等积投影计算子级与父级的正面积相交，并报告最佳父级覆盖率。空间重叠仅验证几何关联，不等同于法定行政归属或边界准确性的人工确认。",
              "- 行政单元数来自 admUnitCount，不能当作人口、官方行政区总数或全球统一口径。",
              "- 每个数据集的年份、来源和许可不同，集成前仍须逐条核对。", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--deep", action="store_true")
    parser.add_argument("--limit", type=int, default=0, help="Maximum deep-download checks per level; metadata coverage always includes all records")
    parser.add_argument("--sample-per-region", type=int, default=0, help="Deep-check largest countries per world region and ADM level; 0 disables stratified sampling")
    args = parser.parse_args()
    records, errors = [], []
    country_names = {}
    country_codes = []
    endpoint_status = {"0": False, "3": False, "4": False, "5": False}
    try:
        country_rows = rows(fetch_json(f"{BASE}/ALL/ADM0/"))
        country_names = {
            str(item.get("boundaryISO") or "").strip(): str(item.get("boundaryName") or item.get("boundaryISO") or "")
            for item in country_rows if str(item.get("boundaryISO") or "").strip()
        }
        country_codes = sorted(country_names)
        endpoint_status["0"] = bool(country_codes)
        if not country_codes:
            errors.append({"level": 0, "error": "ADM0 endpoint returned no usable ISO-3 country codes"})
    except Exception as exc:
        errors.append({"level": 0, "error": f"{type(exc).__name__}: {exc}"})
    for level in (3, 4, 5):
        try:
            items = rows(fetch_json(f"{BASE}/ALL/ADM{level}/"))
            endpoint_status[str(level)] = True
            for item in items:
                iso = str(item.get("boundaryISO") or "").strip()
                if not iso:
                    continue
                try:
                    count = int(float(item.get("admUnitCount") or 0))
                except (TypeError, ValueError):
                    count = 0
                records.append({
                    "iso3": iso, "name": str(item.get("boundaryName") or iso),
                    "region": continent_for_iso(iso), "level": level, "adm_unit_count": count,
                    "year": str(item.get("boundaryYearRepresented") or item.get("boundaryYear") or ""),
                    "license": str(item.get("boundaryLicense") or item.get("licenseDetail") or ""),
                    "source": str(item.get("boundarySource") or ""),
                    "boundary_id": str(item.get("boundaryID") or ""),
                    "geojson_url": geo_url(item),
                    "source_update_date": str(item.get("sourceDataUpdateDate") or ""),
                    "build_date": str(item.get("buildDate") or ""),
                })
        except Exception as exc:
            errors.append({"level": level, "error": f"{type(exc).__name__}: {exc}"})
    if args.deep:
        if args.sample_per_region > 0:
            selected = select_stratified_samples(records, args.sample_per_region)
        else:
            selected = []
            for level in (3, 4, 5):
                group = [r for r in records if r["level"] == level]
                selected.extend(group[:args.limit] if args.limit > 0 else group)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(deep_check, selected))
        result_by_key = {}
        for record, result in zip(selected, results):
            result_by_key[(record["iso3"], record["level"], record["boundary_id"])] = result
        for record in records:
            key = (record["iso3"], record["level"], record["boundary_id"])
            record.update(result_by_key.get(key, {"deep_status": "not_checked_limit"}))
    else:
        for record in records:
            record["deep_status"] = "not_checked"
    missing_by_level = {}
    for level in (3, 4, 5):
        if not endpoint_status[str(level)] or not endpoint_status["0"]:
            missing_by_level[str(level)] = None
        else:
            present = {r["iso3"] for r in records if r["level"] == level}
            missing_by_level[str(level)] = sorted(set(country_codes) - present)
    diagnostics = metadata_diagnostics(records)
    report = {"generated_at": datetime.now(timezone.utc).isoformat(),
              "source": BASE, "deep_audit": args.deep, "limit_per_level": args.limit, "sample_per_region": args.sample_per_region,
              "audit_status": "complete" if all(endpoint_status.values()) and not errors else "partial",
              "endpoint_status": endpoint_status,
              "country_codes": country_codes, "country_names": country_names,
              "missing_by_level": missing_by_level, "metadata_diagnostics": diagnostics,
              "errors": errors, "records": records}
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "admin-coverage.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "admin-coverage.md").write_text(render(report), encoding="utf-8")
    print(f"Records: {len(records)}")
    for level in (3, 4, 5):
        group = [r for r in records if r["level"] == level]
        covered = {r["iso3"] for r in group} & set(country_codes)
        if endpoint_status[str(level)] and country_codes:
            rate = len(covered) / len(country_codes) * 100
            print(f"ADM{level}: {len(group)} records / {len(covered)} of {len(country_codes)} ISO codes ({rate:.1f}%)")
        else:
            print(f"ADM{level}: coverage unavailable (endpoint or denominator unavailable)")
    if errors:
        print(f"Metadata endpoint errors: {len(errors)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
