package cn.timeatlas.app

import org.maplibre.android.maps.Style
import org.maplibre.android.style.expressions.Expression
import org.maplibre.android.style.layers.RasterLayer
import org.maplibre.android.style.layers.SymbolLayer
import org.maplibre.android.style.layers.PropertyFactory.rasterOpacity
import org.maplibre.android.style.layers.PropertyFactory.textField
import org.maplibre.android.style.layers.PropertyFactory.visibility
import org.maplibre.android.style.sources.RasterSource

private const val TIMEATLAS_HILLSHADE_SOURCE = "timeatlas-world-hillshade-source"
private const val TIMEATLAS_HILLSHADE_LAYER = "timeatlas-world-hillshade"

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

internal fun applyMapLayerVisibility(style: Style, terrainEnabled: Boolean, waterEnabled: Boolean) {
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
        if (id.contains("water") || id.contains("waterway")) {
            runCatching {
                layer.setProperties(visibility(if (waterEnabled) "visible" else "none"))
            }
        }
    }
}
