package cn.timeatlas.app

import kotlin.math.PI
import kotlin.math.floor
import kotlin.math.ln
import kotlin.math.tan
import kotlin.math.cos

/**
 * Conservative preflight policy for user-requested MapLibre offline regions.
 *
 * The estimate counts XYZ map tiles only. It does not include style JSON,
 * glyphs, sprites, metadata, or provider-specific extra resources.
 */
internal data class OfflineMapBounds(
    val west: Double,
    val south: Double,
    val east: Double,
    val north: Double
)

internal data class OfflineMapPlan(
    val bounds: OfflineMapBounds,
    val minZoom: Int,
    val maxZoom: Int,
    val estimatedTileCount: Long
)

internal object OfflineMapPolicy {
    const val MAX_ZOOM = 8
    const val MAX_ESTIMATED_TILES = 2_000L
    private const val MAX_MERCATOR_LATITUDE = 85.05112878

    fun createPlan(
        bounds: OfflineMapBounds,
        minZoom: Int,
        maxZoom: Int
    ): OfflineMapPlan {
        require(bounds.west.isFinite() && bounds.east.isFinite() &&
            bounds.south.isFinite() && bounds.north.isFinite()) {
            "Bounds must contain finite coordinates"
        }
        require(bounds.west >= -180.0 && bounds.east <= 180.0 &&
            bounds.west < bounds.east) {
            "Bounds must be ordered within -180°..180°; antimeridian-crossing regions are not supported"
        }
        require(bounds.south >= -90.0 && bounds.north <= 90.0 &&
            bounds.south < bounds.north) {
            "Latitude bounds must be ordered within -90°..90°"
        }
        require(minZoom >= 0 && maxZoom >= minZoom && maxZoom <= MAX_ZOOM) {
            "Zoom range must satisfy 0 ≤ minZoom ≤ maxZoom ≤ $MAX_ZOOM"
        }

        val count = estimateXyzTiles(bounds, minZoom, maxZoom)
        require(count <= MAX_ESTIMATED_TILES) {
            "Region is too large: estimated $count XYZ tiles; limit is $MAX_ESTIMATED_TILES"
        }
        return OfflineMapPlan(bounds, minZoom, maxZoom, count)
    }

    internal fun estimateXyzTiles(
        bounds: OfflineMapBounds,
        minZoom: Int,
        maxZoom: Int
    ): Long {
        var total = 0L
        for (zoom in minZoom..maxZoom) {
            val tileCount = 1L shl zoom
            val westX = longitudeToTileX(bounds.west, tileCount)
            val eastX = longitudeToTileX(bounds.east, tileCount)
            val northY = latitudeToTileY(bounds.north, tileCount)
            val southY = latitudeToTileY(bounds.south, tileCount)
            total += (eastX - westX + 1L) * (southY - northY + 1L)
        }
        return total
    }

    private fun longitudeToTileX(longitude: Double, tileCount: Long): Long {
        val x = floor((longitude + 180.0) / 360.0 * tileCount).toLong()
        return x.coerceIn(0L, tileCount - 1L)
    }

    private fun latitudeToTileY(latitude: Double, tileCount: Long): Long {
        val clamped = latitude.coerceIn(-MAX_MERCATOR_LATITUDE, MAX_MERCATOR_LATITUDE)
        val radians = clamped * PI / 180.0
        val mercator = (1.0 - ln(tan(radians) + 1.0 / cos(radians)) / PI) / 2.0
        return floor(mercator * tileCount).toLong().coerceIn(0L, tileCount - 1L)
    }
}
