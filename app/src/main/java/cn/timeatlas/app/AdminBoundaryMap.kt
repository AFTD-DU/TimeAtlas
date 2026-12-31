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
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import org.maplibre.android.camera.CameraPosition
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.maps.MapLibreMap
import org.maplibre.android.maps.MapView
import org.maplibre.android.maps.Style
import org.maplibre.android.style.layers.FillLayer
import org.maplibre.android.style.layers.LineLayer
import org.maplibre.android.style.layers.PropertyFactory.fillColor
import org.maplibre.android.style.layers.PropertyFactory.fillOpacity
import org.maplibre.android.style.layers.PropertyFactory.lineColor
import org.maplibre.android.style.layers.PropertyFactory.lineWidth
import org.maplibre.android.style.sources.GeoJsonSource

private const val ADMIN_SOURCE_ID = "timeatlas-admin-source"
private const val ADMIN_FILL_LAYER_ID = "timeatlas-admin-fill"
private const val ADMIN_LINE_LAYER_ID = "timeatlas-admin-line"
private const val EMPTY_FEATURE_COLLECTION = """{"type":"FeatureCollection","features":[]}"""

@Composable
fun AdminBoundaryMap(
    geoJson: String,
    modifier: Modifier = Modifier,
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
                map.cameraPosition = CameraPosition.Builder()
                    .target(LatLng(25.0, 0.0))
                    .zoom(1.8)
                    .build()
                map.addOnMapClickListener { point ->
                    val screenPoint = map.projection.toScreenLocation(point)
                    val feature = map.queryRenderedFeatures(screenPoint, arrayOf(ADMIN_FILL_LAYER_ID)).firstOrNull()
                    if (feature == null) {
                        false
                    } else {
                        latestSelection(
                            feature.getStringProperty("shapeID").orEmpty(),
                            feature.getStringProperty("shapeName").orEmpty()
                        )
                        true
                    }
                }
                mapLibreMap = map
            }
        }
    }

    LaunchedEffect(mapLibreMap, geoJson) {
        val style = mapLibreMap?.style ?: return@LaunchedEffect
        val source = style.getSource(ADMIN_SOURCE_ID) as? GeoJsonSource ?: return@LaunchedEffect
        source.setGeoJson(geoJson)
    }
}
