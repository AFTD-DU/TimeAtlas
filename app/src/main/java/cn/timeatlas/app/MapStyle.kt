package cn.timeatlas.app

import org.maplibre.android.maps.Style
import org.maplibre.android.style.expressions.Expression
import org.maplibre.android.style.layers.RasterLayer
import org.maplibre.android.style.layers.FillLayer
import org.maplibre.android.style.sources.VectorSource
import org.maplibre.android.style.layers.PropertyFactory.fillColor
import org.maplibre.android.style.layers.PropertyFactory.fillOpacity
import org.maplibre.android.style.layers.PropertyFactory.fillOutlineColor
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
private const val TIMEATLAS_HYDROLAKES_SOURCE = "timeatlas-hydrolakes-europe-source"
private const val TIMEATLAS_HYDROLAKES_LAYER = "timeatlas-hydrolakes-europe-fill"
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

internal fun applyMapLayerVisibility(style: Style, terrainEnabled: Boolean, waterEnabled: Boolean, hydroEnabled: Boolean, ghslEnabled: Boolean, ghslYear: Int, ghslOpacity: Float, lakesEnabled: Boolean = false) {
    if (style.getSource(TIMEATLAS_HILLSHADE_SOURCE) == null) {
        runCatching {
            style.addSource(
                RasterSource(
                    TIMEATLAS_HILLSHADE_SOURCE,
                    NetworkEndpoints.WORLD_HILLSHADE_TILE,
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
        style.addSource(RasterSource(TIMEATLAS_HYDRO_SOURCE, NetworkEndpoints.HYDRO_REFERENCE_TILE, 256))
        style.addLayer(RasterLayer(TIMEATLAS_HYDRO_LAYER, TIMEATLAS_HYDRO_SOURCE).withProperties(rasterOpacity(0.78f), visibility(if (hydroEnabled) "visible" else "none")))
    }
    style.getLayer(TIMEATLAS_HYDRO_LAYER)?.setProperties(visibility(if (hydroEnabled) "visible" else "none"))
    // HydroLAKES is a bounded Europe pilot, not a global waterbody layer.
    if (style.getSource(TIMEATLAS_HYDROLAKES_SOURCE) == null) runCatching {
        val tiles = TileSet("2.2.0", NetworkEndpoints.hydroLakesEuropeTileTemplate()).apply {
            minZoom = 3f
            maxZoom = 5f
            attribution = NetworkEndpoints.HYDROLAKES_ATTRIBUTION
        }
        style.addSource(VectorSource(TIMEATLAS_HYDROLAKES_SOURCE, tiles))
    }
    if (style.getLayer(TIMEATLAS_HYDROLAKES_LAYER) == null && style.getSource(TIMEATLAS_HYDROLAKES_SOURCE) != null) runCatching {
        val lakes = FillLayer(TIMEATLAS_HYDROLAKES_LAYER, TIMEATLAS_HYDROLAKES_SOURCE)
            .withSourceLayer("hydrolakes")
            .withProperties(
                fillColor("#4B9BA8"),
                fillOpacity(0.58f),
                fillOutlineColor("#1F6670"),
                visibility(if (lakesEnabled) "visible" else "none")
            )
        val firstLabel = style.layers.filterIsInstance<SymbolLayer>().firstOrNull()
        if (firstLabel != null) style.addLayerBelow(lakes, firstLabel.id) else style.addLayer(lakes)
    }
    style.getLayer(TIMEATLAS_HYDROLAKES_LAYER)?.setProperties(visibility(if (lakesEnabled) "visible" else "none"))
    // Only epochs with completed full-raster scans and published preview tiles are selectable.
    val supportedGhslYears = listOf(1975, 2000, 2010, 2020)
    supportedGhslYears.forEach { epoch ->
        val sourceId = "${TIMEATLAS_GHSL_SOURCE}-$epoch"
        val layerId = "${TIMEATLAS_GHSL_LAYER}-$epoch"
        if (style.getSource(sourceId) == null) runCatching {
            val tiles = TileSet("2.2.0", "${NetworkEndpoints.ghslTileTemplate(epoch)}").apply {
                minZoom = 0f
                maxZoom = 4f
                attribution = "JRC GHSL GHS-POP R2023A $epoch · CC BY 4.0"
            }
            style.addSource(RasterSource(sourceId, tiles, 256))
        }
        if (style.getLayer(layerId) == null && style.getSource(sourceId) != null) runCatching {
            val layer = RasterLayer(layerId, sourceId).withProperties(rasterOpacity(ghslOpacity.coerceIn(0.15f, 1.0f)), visibility("none"))
            val firstLabel = style.layers.filterIsInstance<SymbolLayer>().firstOrNull()
            if (firstLabel != null) style.addLayerBelow(layer, firstLabel.id) else style.addLayer(layer)
        }
        style.getLayer(layerId)?.setProperties(visibility(if (ghslEnabled && epoch == ghslYear) "visible" else "none"))
    }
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
