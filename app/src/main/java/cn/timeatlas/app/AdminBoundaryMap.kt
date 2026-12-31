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

private fun boundsForGeoJson(geoJson: String): LatLngBounds? = try {
    val root = JSONObject(geoJson)
    val features = root.optJSONArray("features") ?: JSONArray()
    val builder = LatLngBounds.Builder()
    val count = intArrayOf(0)
    for (index in 0 until features.length()) {
        val geometry = features.optJSONObject(index)?.optJSONObject("geometry") ?: continue
        collectAdminBounds(geometry.opt("coordinates"), builder, count)
    }
    if (count[0] == 0) null else builder.build()
} catch (_: Exception) {
    null
}

private const val EMPTY_FEATURE_COLLECTION = """{"type":"FeatureCollection","features":[]}"""

private fun selectedFeatureCollection(geoJson: String, idProperty: String, selectedId: String?): String {
    if (selectedId.isNullOrBlank()) return EMPTY_FEATURE_COLLECTION
    return try {
        val root = JSONObject(geoJson)
        val features = root.optJSONArray("features") ?: JSONArray()
        val selected = JSONArray()
        for (index in 0 until features.length()) {
            val feature = features.optJSONObject(index) ?: continue
            val properties = feature.optJSONObject("properties") ?: continue
            if (properties.optString(idProperty) == selectedId) selected.put(feature)
        }
        JSONObject().put("type", "FeatureCollection").put("features", selected).toString()
    } catch (_: Exception) {
        EMPTY_FEATURE_COLLECTION
    }
}

@Composable
fun AdminBoundaryMap(
    geoJson: String,
    modifier: Modifier = Modifier,
    idProperty: String = "shapeID",
    fitBounds: Boolean = true,
    selectedFeatureId: String? = null,
    onFeatureSelected: (shapeId: String, shapeName: String) -> Unit
) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val latestSelection by rememberUpdatedState(onFeatureSelected)
    val mapView = remember(context) { MapView(context).also { it.onCreate(Bundle()) } }
    var mapLibreMap by remember { mutableStateOf<MapLibreMap?>(null) }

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
            map.setStyle(Style.Builder().fromUri("https://demotiles.maplibre.org/style.json")) { style ->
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
                // Polygon labels use the feature's own shapeName property.
                // A minimum zoom and collision detection keep dense global views legible.
                val labels = SymbolLayer(ADMIN_LABEL_LAYER_ID, ADMIN_SOURCE_ID).withProperties(
                    textField(get("shapeName")),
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
                            feature.getStringProperty("shapeName").orEmpty()
                        )
                        true
                    }
                }
                mapLibreMap = map
            }
        }
    }

    // Large GeoJSON parsing and coordinate traversal must not run on the UI thread.
    // Keep base geometry updates independent from selection changes so tapping a region
    // does not reset the full source or recalculate camera bounds.
    LaunchedEffect(mapLibreMap, geoJson, fitBounds) {
        val map = mapLibreMap ?: return@LaunchedEffect
        val bounds = withContext(Dispatchers.Default) {
            if (fitBounds) boundsForGeoJson(geoJson) else null
        }
        val style = map.style ?: return@LaunchedEffect
        val source = style.getSource(ADMIN_SOURCE_ID) as? GeoJsonSource ?: return@LaunchedEffect
        source.setGeoJson(geoJson)
        if (bounds != null) {
            map.animateCamera(CameraUpdateFactory.newLatLngBounds(bounds, 28))
        }
    }

    LaunchedEffect(mapLibreMap, geoJson, selectedFeatureId, idProperty) {
        val map = mapLibreMap ?: return@LaunchedEffect
        val selectedGeoJson = withContext(Dispatchers.Default) {
            selectedFeatureCollection(geoJson, idProperty, selectedFeatureId)
        }
        val style = map.style ?: return@LaunchedEffect
        (style.getSource(ADMIN_SELECTED_SOURCE_ID) as? GeoJsonSource)
            ?.setGeoJson(selectedGeoJson)
    }
}
