package cn.timeatlas.app

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.Locale

/**
 * Queries Copernicus DEM 2021 GLO-90 through Open-Meteo's documented elevation endpoint.
 * The returned value is a DSM surface elevation, not a bare-earth DTM measurement.
 */
internal suspend fun fetchCopernicusElevation(latitude: Double, longitude: Double): Double =
    withContext(Dispatchers.IO) {
        require(latitude.isFinite() && latitude in -90.0..90.0) { "Invalid latitude" }
        require(longitude.isFinite() && longitude in -180.0..180.0) { "Invalid longitude" }
        val url = URL(
            "https://api.open-meteo.com/v1/elevation?latitude=" +
                String.format(Locale.US, "%.6f", latitude) +
                "&longitude=" + String.format(Locale.US, "%.6f", longitude)
        )
        val connection = (url.openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 10000
            readTimeout = 15000
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "TimeAtlas-Android/0.8.2")
        }
        try {
            val status = connection.responseCode
            if (status !in 200..299) throw IllegalStateException("Elevation service HTTP $status")
            val body = connection.inputStream.bufferedReader().use { it.readText() }
            val json = JSONObject(body)
            val values = json.optJSONArray("elevation")
                ?: throw IllegalStateException("Elevation response missing values")
            if (values.length() < 1 || values.isNull(0)) {
                throw IllegalStateException("No elevation value for coordinate")
            }
            val value = values.getDouble(0)
            if (!value.isFinite()) throw IllegalStateException("Invalid elevation value")
            value
        } finally {
            connection.disconnect()
        }
    }
