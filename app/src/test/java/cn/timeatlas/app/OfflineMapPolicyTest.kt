package cn.timeatlas.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class OfflineMapPolicyTest {
    @Test
    fun estimatesAtLeastOneTileAtZoomZero() {
        val plan = OfflineMapPolicy.createPlan(
            OfflineMapBounds(west = -1.0, south = -1.0, east = 1.0, north = 1.0),
            minZoom = 0,
            maxZoom = 0
        )
        assertEquals(1L, plan.estimatedTileCount)
    }

    @Test
    fun higherZoomAddsMoreTilesForSameBounds() {
        val bounds = OfflineMapBounds(west = 13.3, south = 52.4, east = 13.5, north = 52.6)
        val low = OfflineMapPolicy.createPlan(bounds, 5, 5)
        val high = OfflineMapPolicy.createPlan(bounds, 5, 8)
        assert(high.estimatedTileCount > low.estimatedTileCount)
    }

    @Test
    fun rejectsInvalidAndAntimeridianCrossingBounds() {
        assertThrows(IllegalArgumentException::class.java) {
            OfflineMapPolicy.createPlan(OfflineMapBounds(10.0, 0.0, 5.0, 5.0), 0, 4)
        }
        assertThrows(IllegalArgumentException::class.java) {
            OfflineMapPolicy.createPlan(OfflineMapBounds(170.0, -5.0, -170.0, 5.0), 0, 4)
        }
        assertThrows(IllegalArgumentException::class.java) {
            OfflineMapPolicy.createPlan(OfflineMapBounds(0.0, 0.0, 5.0, 5.0), 0, 9)
        }
    }

    @Test
    fun rejectsRegionsExceedingConservativeTileBudget() {
        assertThrows(IllegalArgumentException::class.java) {
            OfflineMapPolicy.createPlan(OfflineMapBounds(-100.0, -60.0, 100.0, 60.0), 0, 8)
        }
    }

    @Test
    fun clampsPolarBoundsToWebMercatorCoverage() {
        val plan = OfflineMapPolicy.createPlan(
            OfflineMapBounds(-10.0, 86.0, 10.0, 89.0),
            minZoom = 0,
            maxZoom = 2
        )
        assert(plan.estimatedTileCount > 0L)
    }
}
