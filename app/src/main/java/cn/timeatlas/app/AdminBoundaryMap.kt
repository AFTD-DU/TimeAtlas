package cn.timeatlas.app

import android.os.Bundle
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import org.maplibre.android.camera.CameraPosition
import org.maplibre.android.camera.CameraUpdateFactory
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.geometry.LatLngBounds
import org.maplibre.android.maps.MapLibreMap
import org.maplibre.android.maps.MapView
import org.maplibre.android.maps.Style
import org.maplibre.android.style.layers.FillLayer
import org.maplibre.android.style.layers.LineLayer
import org.maplibre.android.style.layers.SymbolLayer
import org.maplibre.android.style.expressions.Expression
import org.maplibre.android.style.expressions.Expression.get
import org.maplibre.android.style.layers.PropertyFactory.fillColor
import org.maplibre.android.style.layers.PropertyFactory.fillOpacity
import org.maplibre.android.style.layers.PropertyFactory.lineColor
import org.maplibre.android.style.layers.PropertyFactory.lineWidth
import org.maplibre.android.style.layers.PropertyFactory.textAllowOverlap
import org.maplibre.android.style.layers.PropertyFactory.textColor
import org.maplibre.android.style.layers.PropertyFactory.textField
import org.maplibre.android.style.layers.PropertyFactory.textHaloColor
import org.maplibre.android.style.layers.PropertyFactory.textHaloWidth
import org.maplibre.android.style.layers.PropertyFactory.textIgnorePlacement
import org.maplibre.android.style.layers.PropertyFactory.textSize
import org.maplibre.android.style.sources.GeoJsonSource
import org.json.JSONArray
import org.json.JSONObject
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private const val ADMIN_SOURCE_ID = "timeatlas-admin-source"
private const val ADMIN_FILL_LAYER_ID = "timeatlas-admin-fill"
private const val ADMIN_LINE_LAYER_ID = "timeatlas-admin-line"
private const val ADMIN_SELECTED_SOURCE_ID = "timeatlas-admin-selected-source"
private const val ADMIN_SELECTED_FILL_ID = "timeatlas-admin-selected-fill"
private const val ADMIN_SELECTED_LINE_ID = "timeatlas-admin-selected-line"
private const val ADMIN_LABEL_LAYER_ID = "timeatlas-admin-labels"

private data class AdminGeoJsonDocument(
    val featuresById: Map<String, JSONObject>,
    val bounds: LatLngBounds?
)

private fun collectAdminBounds(value: Any?, builder: LatLngBounds.Builder, count: IntArray) {
    if (value !is JSONArray) return
    if (value.length() >= 2 && value.opt(0) is Number && value.opt(1) is Number) {
        val longitude = (value.opt(0) as Number).toDouble()
        val latitude = (value.opt(1) as Number).toDouble()
        if (longitude in -180.0..180.0 && latitude in -90.0..90.0) {
            builder.include(LatLng(latitude, longitude))
            count[0]++
        }
        return
    }
    for (index in 0 until value.length()) collectAdminBounds(value.opt(index), builder, count)
}

private fun parseAdminGeoJson(geoJson: String, idProperty: String): AdminGeoJsonDocument = try {
    val root = JSONObject(geoJson)
    val sourceFeatures = root.optJSONArray("features") ?: JSONArray()
    val featuresById = LinkedHashMap<String, JSONObject>(sourceFeatures.length())
    val builder = LatLngBounds.Builder()
    val count = intArrayOf(0)
    for (index in 0 until sourceFeatures.length()) {
        val feature = sourceFeatures.optJSONObject(index) ?: continue
        val properties = feature.optJSONObject("properties")
        val featureId = properties?.optString(idProperty).orEmpty()
        if (featureId.isNotBlank() && !featuresById.containsKey(featureId)) {
            featuresById[featureId] = feature
        }
        val geometry = feature.optJSONObject("geometry") ?: continue
        collectAdminBounds(geometry.opt("coordinates"), builder, count)
    }
    AdminGeoJsonDocument(featuresById, if (count[0] == 0) null else builder.build())
} catch (_: Exception) {
    AdminGeoJsonDocument(emptyMap(), null)
}

private const val EMPTY_FEATURE_COLLECTION = """{"type":"FeatureCollection","features":[]}"""

private fun selectedFeatureCollection(
    document: AdminGeoJsonDocument,
    selectedId: String?
): String {
    if (selectedId.isNullOrBlank()) return EMPTY_FEATURE_COLLECTION
    val feature = document.featuresById[selectedId] ?: return EMPTY_FEATURE_COLLECTION
    return try {
        JSONObject().put("type", "FeatureCollection")
            .put("features", JSONArray().put(feature))
            .toString()
    } catch (_: Exception) {
        EMPTY_FEATURE_COLLECTION
    }
}

@Composable
fun AdminBoundaryMap(
    geoJson: String,
    modifier: Modifier = Modifier,
    idProperty: String = "shapeID",
    labelProperty: String = "shapeName",
    fitBounds: Boolean = true,
    selectedFeatureId: String? = null,
    languageTag: String = "zh-CN",
    onFeatureSelected: (shapeId: String, shapeName: String) -> Unit
) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val latestSelection by rememberUpdatedState(onFeatureSelected)
    val mapView = remember(context) { MapView(context).also { it.onCreate(Bundle()) } }
    var mapLibreMap by remember { mutableStateOf<MapLibreMap?>(null) }
    var styleReady by remember { mutableStateOf(false) }
    var geoJsonDocument by remember(mapLibreMap, geoJson) {
        mutableStateOf<AdminGeoJsonDocument?>(null)
    }

    DisposableEffect(lifecycle, mapView) {
        val observer = LifecycleEventObserver { _, event ->
            when (event) {
                Lifecycle.Event.ON_START -> mapView.onStart()
                Lifecycle.Event.ON_RESUME -> mapView.onResume()
                Lifecycle.Event.ON_PAUSE -> mapView.onPause()
                Lifecycle.Event.ON_STOP -> mapView.onStop()
                else -> Unit
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            mapView.onDestroy()
            mapLibreMap = null
        }
    }

    AndroidView(factory = { mapView }, modifier = modifier.fillMaxWidth())

    LaunchedEffect(mapView) {
        mapView.getMapAsync { map ->
            map.setStyle(Style.Builder().fromUri("https://tiles.openfreemap.org/styles/liberty")) { style ->
                applyLocalizedMapLabels(style, languageTag)
                applyMapLayerVisibility(style, terrainEnabled = false, waterEnabled = true, hydroEnabled = false, ghslEnabled = false, ghslYear = 2020, ghslOpacity = 0.72f)
                style.addSource(GeoJsonSource(ADMIN_SOURCE_ID, EMPTY_FEATURE_COLLECTION))
                style.addLayer(
                    FillLayer(ADMIN_FILL_LAYER_ID, ADMIN_SOURCE_ID).withProperties(
                        fillColor(android.graphics.Color.parseColor("#397D83")),
                        fillOpacity(0.24f)
                    )
                )
                style.addLayer(
                    LineLayer(ADMIN_LINE_LAYER_ID, ADMIN_SOURCE_ID).withProperties(
                        lineColor(android.graphics.Color.parseColor("#15545C")),
                        lineWidth(1.2f)
                    )
                )
                style.addSource(GeoJsonSource(ADMIN_SELECTED_SOURCE_ID, EMPTY_FEATURE_COLLECTION))
                style.addLayer(
                    FillLayer(ADMIN_SELECTED_FILL_ID, ADMIN_SELECTED_SOURCE_ID).withProperties(
                        fillColor(android.graphics.Color.parseColor("#E8A83E")),
                        fillOpacity(0.48f)
                    )
                )
                style.addLayer(
                    LineLayer(ADMIN_SELECTED_LINE_ID, ADMIN_SELECTED_SOURCE_ID).withProperties(
                        lineColor(android.graphics.Color.parseColor("#B86B12")),
                        lineWidth(2.8f)
                    )
                )
                val language = languageTag.substringBefore('-').substringBefore('_').lowercase()
                val nameFields = buildList {
                    add(labelProperty)
                    if (language == "zh") {
                        add("shapeName:zh-Hans")
                        add("shapeName:zh")
                        add("name:zh")
                    } else {
                        add("shapeName:$language")
                        add("name:$language")
                    }
                    add("shapeName")
                    add("shapeNameEN")
                    add("name")
                }.filter { it.isNotBlank() }.distinct()
                val adminNameExpressionJson = "[\"coalesce\"," + nameFields.joinToString(",") { field -> "[\"get\",\"$field\"]" } + "]"
                val localizedAdminName = Expression.raw(adminNameExpressionJson)
                val labels = SymbolLayer(ADMIN_LABEL_LAYER_ID, ADMIN_SOURCE_ID).withProperties(
                    textField(localizedAdminName),
                    textSize(11f),
                    textColor(android.graphics.Color.parseColor("#17383B")),
                    textHaloColor(android.graphics.Color.WHITE),
                    textHaloWidth(1.4f),
                    textAllowOverlap(false),
                    textIgnorePlacement(false)
                )
                labels.setMinZoom(3.0f)
                style.addLayer(labels)
                map.cameraPosition = CameraPosition.Builder()
                    .target(LatLng(25.0, 0.0))
                    .zoom(1.8)
                    .build()
                map.addOnMapClickListener { point ->
                    val screenPoint = map.projection.toScreenLocation(point)
                    val feature = map.queryRenderedFeatures(screenPoint, ADMIN_FILL_LAYER_ID).firstOrNull()
                    if (feature == null) {
                        false
                    } else {
                        latestSelection(
                            feature.getStringProperty(idProperty).orEmpty(),
                            feature.getStringProperty(labelProperty).orEmpty()
                        )
                        true
                    }
                }
                mapLibreMap = map
                styleReady = true
            }
        }
    }

    LaunchedEffect(mapLibreMap, styleReady, languageTag) {
        if (!styleReady) return@LaunchedEffect
        mapLibreMap?.style?.let { style ->
            applyLocalizedMapLabels(style, languageTag)
        }
    }

    // Parse the full GeoJSON only once per map/data change. Bounds and selection
    // highlighting reuse this immutable parsed feature list on a background dispatcher.
    LaunchedEffect(mapLibreMap, geoJson, idProperty) {
        val map = mapLibreMap ?: return@LaunchedEffect
        val document = withContext(Dispatchers.Default) { parseAdminGeoJson(geoJson, idProperty) }
        geoJsonDocument = document
        val style = map.style ?: return@LaunchedEffect
        val source = style.getSource(ADMIN_SOURCE_ID) as? GeoJsonSource ?: return@LaunchedEffect
        source.setGeoJson(geoJson)
    }

    LaunchedEffect(mapLibreMap, geoJsonDocument, fitBounds) {
        if (!fitBounds) return@LaunchedEffect
        val map = mapLibreMap ?: return@LaunchedEffect
        val document = geoJsonDocument ?: return@LaunchedEffect
        document.bounds?.let { bounds ->
            map.animateCamera(CameraUpdateFactory.newLatLngBounds(bounds, 28))
        }
    }

    LaunchedEffect(mapLibreMap, geoJsonDocument, selectedFeatureId) {
        val map = mapLibreMap ?: return@LaunchedEffect
        val document = geoJsonDocument ?: return@LaunchedEffect
        val selectedGeoJson = withContext(Dispatchers.Default) {
            selectedFeatureCollection(document, selectedFeatureId)
        }
        val style = map.style ?: return@LaunchedEffect
        (style.getSource(ADMIN_SELECTED_SOURCE_ID) as? GeoJsonSource)
            ?.setGeoJson(selectedGeoJson)
    }
}
