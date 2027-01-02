# Offline map provider and SDK policy

Updated: 2027-01-02

## Current implementation boundary

TimeAtlas currently has a conservative offline-region preflight (OfflineMapPolicy) and JVM tests only. It validates ordered geographic bounds, rejects antimeridian-crossing bounds, clamps calculations to the Web Mercator latitude limit, limits zoom to 0–8, and rejects estimates above 2,000 XYZ tiles.

There is no MapLibre offline-region creation, download UI, progress display, pause/resume, deletion UI, or verified full-offline map mode yet. The tile estimate excludes style JSON, glyphs, sprites, and other provider resources; it is not a prediction of final download size.

## SDK compatibility verified against the pinned dependency

The Android app pins org.maplibre.gl:android-sdk:11.8.0. The corresponding upstream source tag is android-v11.8.0, not the current 13.x documentation.

Verified 11.8.0 APIs:

- OfflineManager.getInstance(context)
- OfflineManager.createOfflineRegion(definition, metadata, callback)
- OfflineRegion.setObserver(observer)
- OfflineRegion.setDownloadState(STATE_ACTIVE / STATE_INACTIVE)
- OfflineRegion.getStatus(callback)
- OfflineRegion.delete(callback)
- OfflineTilePyramidRegionDefinition(styleURL, bounds, minZoom, maxZoom, pixelRatio, includeIdeographs)

A newly created region is inactive; the app must explicitly activate it to begin downloading. Status includes completed resources, completed tile count, and downloaded byte size. The SDK calls callbacks/observer events on the main thread. The API verification is source-level only; it is not an app integration or device test.

Upstream source: [OfflineManager.kt, android-v11.8.0](https://github.com/maplibre/maplibre-native/blob/android-v11.8.0/platform/android/MapLibreAndroid/src/main/java/org/maplibre/android/offline/OfflineManager.kt) · [OfflineRegion.kt, android-v11.8.0](https://github.com/maplibre/maplibre-native/blob/android-v11.8.0/platform/android/MapLibreAndroid/src/main/java/org/maplibre/android/offline/OfflineRegion.kt) · [OfflineTilePyramidRegionDefinition.kt, android-v11.8.0](https://github.com/maplibre/maplibre-native/blob/android-v11.8.0/platform/android/MapLibreAndroid/src/main/java/org/maplibre/android/offline/OfflineTilePyramidRegionDefinition.kt).

## Current basemap provider limits

The current basemap style is OpenFreeMap Liberty (https://tiles.openfreemap.org/styles/liberty). OpenFreeMap's current Terms of Service explicitly allow user-triggered offline areas subject to all of these conditions:

- Each individual download is at most 3,000 tiles and at most 50 MB.
- Use at most four parallel requests, or MapLibre Native's built-in offline download at its default settings.
- Send a unique User-Agent identifying the app.
- Each download must be explicitly initiated by the user. Larger routes/areas must be split into separate user-started downloads within the limits.
- Preserve the required OpenFreeMap / OpenMapTiles / OpenStreetMap attribution.

Sources: [OpenFreeMap Terms of Service](https://openfreemap.org/tos/) and [OpenFreeMap FAQ](https://openfreemap.org/).

The existing 2,000-XYZ-tile preflight limit is intentionally stricter than the provider's 3,000-tile ceiling. It does not enforce the 50 MB resource-size ceiling, and the app has not yet verified how to supply an app-identifying User-Agent through the pinned SDK. Therefore the download feature must remain disabled until both requirements have a tested implementation. Do not treat the MapLibre SDK's default concurrency as proof that the User-Agent requirement is satisfied.

Do not use tile.openstreetmap.org as an offline-download source: the OSM Foundation tile policy prohibits prefetching/offline downloads on that service. OpenFreeMap is a distinct provider with its own explicit offline terms.

## Implementation gates

1. Confirm a supported way to set and verify an app-identifying User-Agent for MapLibre Native 11.8.0; do not spoof another application.
2. Keep each user-started region under the tile cap and enforce the provider's byte ceiling with a safe stop/pause path; account for non-tile resources, not just XYZ estimates.
3. Build a small-area-only UI with a clear size warning and explicit confirmation. No background, automatic, global, or country-wide prefetch.
4. Register observers before activation; surface progress, recoverable errors, pause/resume, completed/inactive state, and deletion.
5. Confirm the same style URL and all required resources are available locally; OFFLINE mode must not silently fetch uncached styles, glyphs, sprites, or overlays.
6. Run unit tests, Android CI, and real-device tests including interruption, low storage, app restart, and offline launch before calling the feature usable.

## Current status

- Preflight policy and tests: implemented in source; CI validation for the latest commit is pending.
- SDK 11.8.0 API audit: completed at source level.
- Provider terms review: completed from current published OpenFreeMap terms.
- User-Agent implementation, byte-cap enforcement, download UI, and device verification: not implemented.
