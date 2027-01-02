package cn.timeatlas.app

/**
 * Central registry for externally hosted services.
 *
 * Keep provider identity and URL construction in one place so region-aware
 * routing and validated fallback sources can be added without scattering URLs
 * across map and data screens. This first version intentionally defines only
 * the currently used official/public endpoints; it does not claim that any
 * endpoint is reachable from mainland China.
 */
internal object NetworkEndpoints {
    const val MAP_STYLE = "https://tiles.openfreemap.org/styles/liberty"
    const val WORLD_HILLSHADE_TILE =
        "https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{z}/{y}/{x}"
    const val HYDRO_REFERENCE_TILE =
        "https://tiles.arcgis.com/tiles/P3ePLMYs2RVChkJx/arcgis/rest/services/Esri_Hydro_Reference_Overlay/MapServer/tile/{z}/{y}/{x}"
    const val DATA_CATALOG =
        "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/main/docs/data-catalog.json"
    const val GLOTTOLOG_CSV =
        "https://zenodo.org/records/24104033/files/languages_and_dialects_geo.csv?download=1"

    /** Europe pilot only: HydroLAKES v1 MVT, zoom 3–5. */
    fun hydroLakesEuropeTileTemplate(): String =
        "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/hydrolakes/europe/{z}/{x}/{y}.pbf"

    const val HYDROLAKES_ATTRIBUTION = "HydroLAKES v1 · HydroSHEDS · CC BY 4.0"

    fun ghslTileTemplate(year: Int): String {
        require(year in SUPPORTED_GHSL_YEARS) { "Unsupported GHSL preview epoch: $year" }
        return "https://raw.githubusercontent.com/AFTD-DU/TimeAtlas/gh-pages/ghsl/$year/1km/{z}/{x}/{y}.png"
    }

    fun nasaPowerClimate(latitude: Double, longitude: Double): String {
        require(latitude in -90.0..90.0 && longitude in -180.0..180.0)
        return "https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=T2M%2CRH2M%2CIMERG_PRECTOT%2CWS10M&community=RE&longitude=$longitude&latitude=$latitude&format=JSON"
    }

    fun worldPopPoint(latitude: Double, longitude: Double, year: Int): String {
        require(latitude in -60.0..84.0 && longitude in -180.0..180.0)
        require(year in 2015..2030)
        return "https://api.worldpop.org/v3/point?lon=$longitude&lat=$latitude&year=$year"
    }

    fun nominatimSearch(encodedQuery: String, encodedLanguage: String): String =
        "https://nominatim.openstreetmap.org/search?q=$encodedQuery&format=jsonv2&limit=10&addressdetails=1&namedetails=1&accept-language=$encodedLanguage"

    private val SUPPORTED_GHSL_YEARS = setOf(1975, 2000, 2010, 2020)
}


/** User-selected network preference. Routing behavior is activated incrementally. */
internal enum class NetworkMode(val storedValue: String) {
    AUTO("auto"),
    GLOBAL("global"),
    CHINA("china"),
    OFFLINE("offline");

    /** True only when this mode permits optional HTTP data refreshes. */
    val allowsRemoteDataRefresh: Boolean
        get() = this != OFFLINE

    companion object {
        fun fromStoredValue(value: String?): NetworkMode =
            values().firstOrNull { it.storedValue == value } ?: AUTO
    }
}
