package cn.timeatlas.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class NetworkEndpointsTest {
    @Test
    fun networkModePersistsStableValuesAndDefaultsSafely() {
        assertEquals(NetworkMode.AUTO, NetworkMode.fromStoredValue(null))
        assertEquals(NetworkMode.AUTO, NetworkMode.fromStoredValue("unknown"))
        assertEquals(NetworkMode.GLOBAL, NetworkMode.fromStoredValue("global"))
        assertEquals(NetworkMode.CHINA, NetworkMode.fromStoredValue("china"))
        assertEquals(NetworkMode.OFFLINE, NetworkMode.fromStoredValue("offline"))
        assertEquals("china", NetworkMode.CHINA.storedValue)
        assertEquals(true, NetworkMode.AUTO.allowsRemoteDataRefresh)
        assertEquals(true, NetworkMode.GLOBAL.allowsRemoteDataRefresh)
        assertEquals(true, NetworkMode.CHINA.allowsRemoteDataRefresh)
        assertEquals(false, NetworkMode.OFFLINE.allowsRemoteDataRefresh)
    }

    @Test
    fun ghslTemplatesOnlyExposeAuditedEpochs() {
        assertEquals(
            "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/ghsl/1975/1km/{z}/{x}/{y}.png",
            NetworkEndpoints.ghslTileTemplate(1975)
        )
        assertEquals(
            "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/ghsl/2020/1km/{z}/{x}/{y}.png",
            NetworkEndpoints.ghslTileTemplate(2020)
        )
        assertThrows(IllegalArgumentException::class.java) {
            NetworkEndpoints.ghslTileTemplate(1985)
        }
    }

    @Test
    fun hydroLakesEuropeTemplateIsExplicitlyRegionalAndUsesPublishedVectorTiles() {
        assertEquals(
            "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/hydrolakes/europe/{z}/{x}/{y}.pbf",
            NetworkEndpoints.hydroLakesEuropeTileTemplate()
        )
        assertEquals("HydroLAKES v1 · HydroSHEDS · CC BY 4.0", NetworkEndpoints.HYDROLAKES_ATTRIBUTION)
    }

    @Test
    fun worldPopPointValidatesCoordinatesAndYear() {
        assertEquals(
            "https://api.worldpop.org/v3/point?lon=13.4&lat=52.5&year=2025",
            NetworkEndpoints.worldPopPoint(52.5, 13.4, 2025)
        )
        assertThrows(IllegalArgumentException::class.java) {
            NetworkEndpoints.worldPopPoint(90.1, 13.4, 2025)
        }
        assertThrows(IllegalArgumentException::class.java) {
            NetworkEndpoints.worldPopPoint(52.5, 13.4, 2031)
        }
    }

    @Test
    fun climateEndpointRejectsOutOfRangeCoordinates() {
        assertEquals(
            "https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M%2CRH2M%2CIMERG_PRECTOT%2CWS10M&community=RE&longitude=13.4&latitude=52.5&format=JSON",
            NetworkEndpoints.nasaPowerClimate(52.5, 13.4)
        )
        assertThrows(IllegalArgumentException::class.java) {
            NetworkEndpoints.nasaPowerClimate(52.5, 181.0)
        }
    }

    @Test
    fun placeSearchUsesAlreadyEncodedParameters() {
        val url = NetworkEndpoints.nominatimSearch("New+York", "zh-CN")
        assert(url.contains("q=New+York"))
        assert(url.contains("accept-language=zh-CN"))
    }
}
