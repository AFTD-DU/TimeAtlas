package cn.timeatlas.app

import org.maplibre.android.maps.Style
import org.maplibre.android.style.expressions.Expression
import org.maplibre.android.style.layers.RasterLayer
import org.maplibre.android.style.layers.CircleLayer
import org.maplibre.android.style.sources.GeoJsonSource
import org.maplibre.android.style.layers.SymbolLayer
import org.maplibre.android.style.layers.PropertyFactory.rasterOpacity
import org.maplibre.android.style.layers.PropertyFactory.circleColor
import org.maplibre.android.style.layers.PropertyFactory.circleRadius
import org.maplibre.android.style.layers.PropertyFactory.circleOpacity
import org.maplibre.android.style.layers.PropertyFactory.circleStrokeColor
import org.maplibre.android.style.layers.PropertyFactory.circleStrokeWidth
import org.maplibre.android.style.layers.PropertyFactory.textField
import org.maplibre.android.style.layers.PropertyFactory.visibility
import org.maplibre.android.style.sources.RasterSource
import org.maplibre.android.style.sources.TileSet

private const val TIMEATLAS_HILLSHADE_SOURCE = "timeatlas-world-hillshade-source"
private const val TIMEATLAS_HILLSHADE_LAYER = "timeatlas-world-hillshade"
private const val TIMEATLAS_HYDRO_SOURCE = "timeatlas-hydro-reference-source"
private const val TIMEATLAS_HYDRO_LAYER = "timeatlas-hydro-reference"
private const val TIMEATLAS_GHSL_SOURCE = "timeatlas-ghsl-2020-source"
private const val TIMEATLAS_GHSL_LAYER = "timeatlas-ghsl-2020-layer"
private const val TIMEATLAS_LANGUAGE_SOURCE = "timeatlas-glottolog-source"
private const val TIMEATLAS_LANGUAGE_LAYER = "timeatlas-glottolog-points"

internal fun applyLocalizedMapLabels(style: Style, languageTag: String) {
    val language = languageTag.substringBefore('-').substringBefore('_').lowercase()
    val fields = buildList {
        if (language == "zh") {
            add("name:zh-Hans")
            add("name:zh")
            add("name_zh")
            add("name:nonlatin")
        } else {
            add("name:$language")
            add("name_$language")
        }
        add("name")
        add("name_en")
        add("ref")
    }.distinct()
    val expressionJson = "[\"coalesce\"," + fields.joinToString(",") { field -> "[\"get\",\"$field\"]" } + "]"
    val expression = Expression.raw(expressionJson)
    style.layers.filterIsInstance<SymbolLayer>().forEach { layer ->
        val id = layer.id.lowercase()
        val isNameLabel = listOf("label", "place", "poi", "road", "transportation", "water").any { token -> id.contains(token) }
        if (isNameLabel && !id.startsWith("timeatlas-admin-")) {
            layer.setProperties(textField(expression))
        }
    }
}

internal fun applyMapLayerVisibility(style: Style, terrainEnabled: Boolean, waterEnabled: Boolean, hydroEnabled: Boolean, ghslEnabled: Boolean) {
    if (style.getSource(TIMEATLAS_HILLSHADE_SOURCE) == null) {
        runCatching {
            style.addSource(
                RasterSource(
                    TIMEATLAS_HILLSHADE_SOURCE,
                    "https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}",
                    256
                )
            )
            val hillshade = RasterLayer(TIMEATLAS_HILLSHADE_LAYER, TIMEATLAS_HILLSHADE_SOURCE)
                .withProperties(rasterOpacity(0.34f), visibility(if (terrainEnabled) "visible" else "none"))
            style.addLayerAt(hillshade, 1)
        }
    }
    style.getLayer(TIMEATLAS_HILLSHADE_LAYER)?.setProperties(
        visibility(if (terrainEnabled) "visible" else "none")
    )
    style.layers.forEach { layer ->
        val id = layer.id.lowercase()
        if (id.contains("water") || id.contains("waterway")) runCatching { layer.setProperties(visibility(if (waterEnabled) "visible" else "none")) }
    }
    if (style.getSource(TIMEATLAS_HYDRO_SOURCE) == null) runCatching {
        style.addSource(RasterSource(TIMEATLAS_HYDRO_SOURCE, "https://tiles.arcgis.com/tiles/P3ePLMYs2RVChkJx/arcgis/rest/services/Esri_Hydro_Reference_Overlay/MapServer/tile/{z}/{y}/{x}", 256))
        style.addLayer(RasterLayer(TIMEATLAS_HYDRO_LAYER, TIMEATLAS_HYDRO_SOURCE).withProperties(rasterOpacity(0.78f), visibility(if (hydroEnabled) "visible" else "none")))
    }
    style.getLayer(TIMEATLAS_HYDRO_LAYER)?.setProperties(visibility(if (hydroEnabled) "visible" else "none"))
    if (style.getSource(TIMEATLAS_GHSL_SOURCE) == null) runCatching {
        val tiles = TileSet("2.2.0", "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/ghsl/2020/1km/{z}/{x}/{y}.png").apply {
            minZoom = 0f
            maxZoom = 4f
            bounds = arrayOf(-180f, -85.051129f, 180f, 85.051129f)
            attribution = "JRC GHSL GHS-POP R2023A 2020 · CC BY 4.0"
        }
        style.addSource(RasterSource(TIMEATLAS_GHSL_SOURCE, tiles, 256))
        val layer = RasterLayer(TIMEATLAS_GHSL_LAYER, TIMEATLAS_GHSL_SOURCE)
            .withProperties(rasterOpacity(0.72f), visibility(if (ghslEnabled) "visible" else "none"))
        val firstLabel = style.layers.filterIsInstance<SymbolLayer>().firstOrNull()
        if (firstLabel != null) style.addLayerBelow(layer, firstLabel.id) else style.addLayer(layer)
    }
    style.getLayer(TIMEATLAS_GHSL_LAYER)?.setProperties(visibility(if (ghslEnabled) "visible" else "none"))
}
internal fun applyGlottologLanguagePoints(style: Style, enabled: Boolean, geoJson: String? = null) {
    if (style.getSource(TIMEATLAS_LANGUAGE_SOURCE) == null && !geoJson.isNullOrBlank()) runCatching { style.addSource(GeoJsonSource(TIMEATLAS_LANGUAGE_SOURCE, geoJson)) }
    if (style.getLayer(TIMEATLAS_LANGUAGE_LAYER) == null && style.getSource(TIMEATLAS_LANGUAGE_SOURCE) != null) runCatching {
        style.addLayer(CircleLayer(TIMEATLAS_LANGUAGE_LAYER, TIMEATLAS_LANGUAGE_SOURCE).withProperties(
            circleRadius(2.8f), circleColor("#B77C3B"), circleOpacity(0.82f), circleStrokeColor("#FFFFFF"), circleStrokeWidth(0.45f),
            visibility(if (enabled) "visible" else "none")
        ))
    }
    style.getLayer(TIMEATLAS_LANGUAGE_LAYER)?.setProperties(visibility(if (enabled) "visible" else "none"))
}
