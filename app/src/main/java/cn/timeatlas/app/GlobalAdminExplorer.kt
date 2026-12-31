package cn.timeatlas.app

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import android.content.Context
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.io.File
import java.security.MessageDigest
import java.util.Locale
import java.text.NumberFormat

private data class PopulationSummary(
    val totalPopulation: Double,
    val density: Double,
    val year: Int,
    val source: String
)

private suspend fun fetchCountryPopulation(context: Context, iso3: String): PopulationSummary = withContext(Dispatchers.IO) {
    val root = JSONObject(getJson(
        context,
        "https://api.worldpop.org/v3/countries/$iso3?year=2025",
        24L * 60L * 60L * 1000L
    ))
    val data = root.optJSONObject("result") ?: root
    val total = sequenceOf("total_population", "population", "totalPopulation")
        .map { data.optDouble(it, Double.NaN) }.firstOrNull { it.isFinite() && it >= 0.0 } ?: Double.NaN
    val density = sequenceOf("population_density", "density", "populationDensity")
        .map { data.optDouble(it, Double.NaN) }.firstOrNull { it.isFinite() && it >= 0.0 } ?: Double.NaN
    if (!total.isFinite() || !density.isFinite()) {
        throw IllegalStateException("Population estimate fields are unavailable")
    }
    PopulationSummary(
        totalPopulation = total,
        density = density,
        year = data.optInt("data_year", 2025),
        source = data.optString("data_source").ifBlank { "WorldPop Global2 R2025A · 100 m" }
    )
}

private data class AdminBoundary(
    val name: String,
    val iso3: String,
    val level: Int,
    val shapeId: String = "",
    val year: String = "",
    val source: String = "",
    val license: String = "",
    val geoJsonUrl: String = ""
)

private data class AdminFeature(
    val name: String,
    val shapeId: String,
    val parentId: String
)

private fun localizedCountryName(iso3: String, fallback: String, locale: Locale): String {
    val iso2 = Locale.getISOCountries().firstOrNull { code ->
        runCatching { Locale("", code).getISO3Country().equals(iso3, true) }.getOrDefault(false)
    } ?: return fallback
    return Locale("", iso2).getDisplayCountry(locale).ifBlank { fallback }
}
private const val ADMIN_CACHE_TTL_MS = 24L * 60L * 60L * 1000L

private fun cacheFile(context: Context, key: String): File {
    val digest = MessageDigest.getInstance("SHA-256")
        .digest(key.toByteArray(Charsets.UTF_8))
        .joinToString("") { "%02x".format(it) }
    val directory = File(context.cacheDir, "timeatlas-admin-cache")
    if (!directory.exists()) directory.mkdirs()
    return File(directory, "$digest.json")
}

private fun fetchJson(url: String): String {
    val connection = URL(url).openConnection() as HttpURLConnection
    try {
        connection.requestMethod = "GET"
        connection.connectTimeout = 15000
        connection.readTimeout = 30000
        connection.setRequestProperty("User-Agent", "TimeAtlas-Android/0.5.0 (global administrative geography)")
        connection.setRequestProperty("Accept", "application/json")
        val code = connection.responseCode
        if (code !in 200..299) throw IllegalStateException("HTTP $code")
        return connection.inputStream.bufferedReader().use { it.readText() }
    } finally {
        connection.disconnect()
    }
}

private suspend fun getJson(context: Context, url: String, ttlMs: Long = ADMIN_CACHE_TTL_MS): String =
    withContext(Dispatchers.IO) {
        val file = cacheFile(context, url)
        val cached = runCatching { if (file.isFile) file.readText() else null }.getOrNull()
        if (cached != null && System.currentTimeMillis() - file.lastModified() < ttlMs) return@withContext cached
        try {
            fetchJson(url).also { fresh ->
                runCatching {
                    val temp = File(file.parentFile, file.name + ".tmp")
                    temp.writeText(fresh)
                    if (!temp.renameTo(file)) {
                        file.writeText(fresh)
                        temp.delete()
                    }
                }
            }
        } catch (error: Exception) {
            if (error.message?.contains("HTTP 404") == true) throw error
            if (cached != null) cached else throw error
        }
    }

private suspend fun loadGlobalBoundaryGeoJson(context: Context): String = withContext(Dispatchers.IO) {
    val url = "https://services.arcgis.com/Sf0q24s0oDKgX14j/ArcGIS/rest/services/geoBoundariesCGAZ_ADM0/FeatureServer/0/query?where=1%3D1&outFields=shapeGroup%2CshapeName&returnGeometry=true&outSR=4326&maxAllowableOffset=0.05&geometryPrecision=4&f=geojson"
    getJson(context, url, 7L * ADMIN_CACHE_TTL_MS)
}
private suspend fun loadGlobalCountries(context: Context): List<AdminBoundary> = withContext(Dispatchers.IO) {
    val json = JSONArray(getJson(context, "https://www.geoboundaries.org/api/current/gbOpen/ALL/ADM0/"))
    buildList {
        for (i in 0 until json.length()) {
            val item = json.optJSONObject(i) ?: continue
            val name = item.optString("boundaryName")
            val iso = item.optString("boundaryISO")
            if (name.isBlank() || iso.isBlank()) continue
            add(AdminBoundary(
                name = name,
                iso3 = iso,
                level = 0,
                year = item.optString("boundaryYearRepresented"),
                source = item.optString("boundarySource"),
                license = item.optString("boundaryLicense"),
                geoJsonUrl = item.optString("simplifiedGeometryGeoJSON").ifBlank { item.optString("gjDownloadURL") }
            ))
        }
    }.distinctBy { it.iso3 }.sortedBy { it.name.lowercase(Locale.ROOT) }
}

private suspend fun loadAdminFeatures(context: Context, country: AdminBoundary, level: Int, parentId: String = ""): Triple<AdminBoundary, List<AdminFeature>, String> =
    withContext(Dispatchers.IO) {
        val metadataText = getJson(context, "https://www.geoboundaries.org/api/current/gbOpen/${country.iso3}/ADM$level/")
        val metadata = if (metadataText.trimStart().startsWith("[")) {
            JSONArray(metadataText).optJSONObject(0) ?: throw IllegalStateException("No boundary metadata")
        } else JSONObject(metadataText)
        val geoUrl = metadata.optString("simplifiedGeometryGeoJSON")
            .ifBlank { metadata.optString("gjDownloadURL") }
        if (geoUrl.isBlank()) throw IllegalStateException("No GeoJSON download URL")
        val geo = JSONObject(getJson(context, geoUrl, 7L * ADMIN_CACHE_TTL_MS))
        val features = geo.optJSONArray("features") ?: JSONArray()
        val mapFeatures = JSONArray()
        val parentField = "ADM${level - 1}_ID"
        var parentFieldCount = 0
        var nonEmptyParentIdCount = 0
        var featurePropertiesCount = 0
        val rows = buildList {
            for (i in 0 until features.length()) {
                val feature = features.optJSONObject(i) ?: continue
                val properties = feature.optJSONObject("properties") ?: continue
                featurePropertiesCount++
                val shapeName = properties.optString("shapeName")
                    .ifBlank { properties.optString("NAME_$level") }
                    .ifBlank { properties.optString("name") }
                val shapeId = properties.optString("shapeID")
                if (properties.has(parentField) && !properties.isNull(parentField)) {
                    parentFieldCount++
                    if (properties.optString(parentField).isNotBlank()) nonEmptyParentIdCount++
                }
                val parent = properties.optString(parentField)
                if (shapeName.isBlank()) continue
                if (parentId.isNotBlank() && parent != parentId) continue
                mapFeatures.put(feature)
                add(AdminFeature(shapeName, shapeId, parent))
            }
        }.distinctBy { it.shapeId.ifBlank { it.name } }.sortedBy { it.name.lowercase(Locale.ROOT) }
        if (parentId.isNotBlank() &&
            (featurePropertiesCount != features.length() ||
                parentFieldCount != features.length() ||
                nonEmptyParentIdCount != features.length())
        ) {
            throw IllegalStateException("ADM$level data has incomplete $parentField parent IDs; safe filtering is unavailable")
        }
        val layer = AdminBoundary(
            name = metadata.optString("boundaryName", country.name),
            iso3 = country.iso3,
            level = level,
            year = metadata.optString("boundaryYearRepresented"),
            source = metadata.optString("boundarySource"),
            license = metadata.optString("boundaryLicense"),
            geoJsonUrl = geoUrl
        )
        val mapGeo = geo.put("features", mapFeatures)
        Triple(layer, rows, mapGeo.toString())
    }

@Composable
fun GlobalAdminExplorer(languageTag: String = "zh-CN", onClose: () -> Unit) {
    var countries by remember { mutableStateOf<List<AdminBoundary>>(emptyList()) }
    var rows by remember { mutableStateOf<List<AdminFeature>>(emptyList()) }
    var selectedFeature by remember { mutableStateOf<AdminFeature?>(null) }
    var selectedCountry by remember { mutableStateOf<AdminBoundary?>(null) }
    var regionPath by remember { mutableStateOf<List<AdminFeature>>(emptyList()) }
    var activeLayer by remember { mutableStateOf<AdminBoundary?>(null) }
    var boundaryGeoJson by remember { mutableStateOf<String?>(null) }
    var globalBoundaryGeoJson by remember { mutableStateOf<String?>(null) }
    var query by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf("") }
    var notice by remember { mutableStateOf("") }
    var population by remember { mutableStateOf<PopulationSummary?>(null) }
    var populationLoading by remember { mutableStateOf(false) }
    var populationFailed by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val appContext = LocalContext.current.applicationContext
    val currentLocale = LocalContext.current.resources.configuration.locale ?: Locale.getDefault()
    val localizedNames = remember(countries, currentLocale) {
        countries.associate { it.iso3 to localizedCountryName(it.iso3, it.name, currentLocale) }
    }
    val selectedCountryLabel = selectedCountry?.let { localizedNames[it.iso3] ?: it.name }.orEmpty()
    val rowsByShapeId = remember(rows) {
        rows.filter { it.shapeId.isNotBlank() }.associateBy { it.shapeId }
    }

    fun loadCountries() {
        scope.launch {
            loading = true
            error = ""
            try {
                countries = loadGlobalCountries(appContext)
                rows = emptyList()
                selectedCountry = null
                regionPath = emptyList()
                activeLayer = null
                boundaryGeoJson = null
            } catch (e: Exception) {
                error = e.message ?: "Network error"
            } finally { loading = false }
        }
    }

    fun loadPopulation(country: AdminBoundary) {
        population = null
        populationFailed = false
        populationLoading = true
        scope.launch {
            try {
                val summary = fetchCountryPopulation(appContext, country.iso3)
                if (selectedCountry?.iso3 == country.iso3) population = summary
            } catch (_: Exception) {
                if (selectedCountry?.iso3 == country.iso3) populationFailed = true
            } finally {
                if (selectedCountry?.iso3 == country.iso3) populationLoading = false
            }
        }
    }

    fun openCountry(country: AdminBoundary) {
        if (loading) return
        selectedCountry = country
        loadPopulation(country)
        scope.launch {
            loading = true
            error = ""
            notice = ""
            selectedCountry = country
            selectedFeature = null
            regionPath = emptyList()
            activeLayer = null
            rows = emptyList()
            boundaryGeoJson = null
            try {
                val result = try {
                    loadAdminFeatures(appContext, country, 1)
                } catch (levelOneError: Exception) {
                    val message = levelOneError.message.orEmpty()
                    val levelOneUnavailable = message.contains("HTTP 404") ||
                        message.contains("No boundary metadata")
                    if (levelOneUnavailable) {
                        loadAdminFeatures(appContext, country, 2)
                    } else {
                        throw levelOneError
                    }
                }
                activeLayer = result.first
                rows = result.second
                boundaryGeoJson = result.third
                if (rows.isEmpty()) notice = "empty_country"
            } catch (e: Exception) {
                error = e.message ?: "Boundary data unavailable"
                rows = emptyList()
            } finally { loading = false }
        }
    }

    fun refreshCurrent() {
        if (loading) return
        val country = selectedCountry
        if (country == null) {
            loadCountries()
            return
        }
        val layer = activeLayer
        if (layer == null) {
            openCountry(country)
            return
        }
        val parentId = regionPath.lastOrNull()?.shapeId.orEmpty()
        scope.launch {
            loading = true
            error = ""
            notice = ""
            try {
                val result = loadAdminFeatures(appContext, country, layer.level, parentId)
                activeLayer = result.first
                rows = result.second
                boundaryGeoJson = result.third
                if (rows.isEmpty()) notice = "empty_region"
            } catch (e: Exception) {
                error = e.message ?: "Refresh failed"
            } finally { loading = false }
        }
    }
    fun openRegion(region: AdminFeature) {
        if (loading) return
        val country = selectedCountry ?: return
        val layer = activeLayer ?: return
        if (layer.level >= 5) return
        if (region.shapeId.isBlank()) {
            notice = "empty_region"
            return
        }
        scope.launch {
            loading = true
            error = ""
            notice = ""
            selectedFeature = null
            val previousPath = regionPath
            val previousRows = rows
            val previousGeoJson = boundaryGeoJson
            val previousLayer = activeLayer
            regionPath = previousPath + region
            val nextLevel = layer.level + 1
            rows = emptyList()
            boundaryGeoJson = null
            try {
                val result = loadAdminFeatures(appContext, country, nextLevel, region.shapeId)
                activeLayer = result.first
                rows = result.second
                boundaryGeoJson = result.third
                if (rows.isEmpty()) notice = "empty_region"
            } catch (e: Exception) {
                regionPath = previousPath
                if (e.message?.contains("HTTP 404") == true) {
                    notice = "empty_region"
                } else {
                    error = e.message ?: "Lower-level data unavailable"
                }
                rows = previousRows
                boundaryGeoJson = previousGeoJson
                activeLayer = previousLayer
            } finally { loading = false }
        }
    }

    LaunchedEffect(Unit) {
        loadCountries()
        try {
            globalBoundaryGeoJson = loadGlobalBoundaryGeoJson(appContext)
        } catch (_: Exception) {
            // Keep the searchable country list usable if the composite map service is unavailable.
        }
    }

    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 10.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            TextButton(enabled = !loading, onClick = {
                when {
                    regionPath.isNotEmpty() && (activeLayer?.level ?: 1) > 1 -> {
                        val country = selectedCountry
                        val oldPath = regionPath
                        val oldRows = rows
                        val oldGeoJson = boundaryGeoJson
                        val oldLayer = activeLayer
                        val previousPath = regionPath.dropLast(1)
                        val previousLevel = (activeLayer?.level ?: 2) - 1
                        val parentId = previousPath.lastOrNull()?.shapeId.orEmpty()
                        regionPath = previousPath
                        notice = ""
                        error = ""
                        if (country != null) scope.launch {
                            loading = true
                            rows = emptyList()
                            boundaryGeoJson = null
                            try {
                                val result = loadAdminFeatures(appContext, country, previousLevel, parentId)
                                activeLayer = result.first
                                rows = result.second
                                boundaryGeoJson = result.third
                            } catch (e: Exception) {
                                regionPath = oldPath
                                rows = oldRows
                                boundaryGeoJson = oldGeoJson
                                activeLayer = oldLayer
                                error = e.message ?: "Load failed"
                            }
                            finally { loading = false }
                        }
                    }
                    selectedCountry != null -> {
                        selectedCountry = null
                        population = null
                        populationLoading = false
                        populationFailed = false
                        selectedFeature = null
                        regionPath = emptyList()
                        activeLayer = null
                        boundaryGeoJson = null
                        rows = emptyList()
                    }
                    else -> onClose()
                }
            }) { Text(stringResource(R.string.admin_back)) }
            Text(stringResource(R.string.admin_title), fontWeight = FontWeight.Bold, color = Color(0xFF1F6670))
            TextButton(enabled = !loading, onClick = { refreshCurrent() }) { Text(stringResource(R.string.admin_refresh)) }
        }

        Text(
            when {
                selectedCountry == null -> stringResource(R.string.admin_global)
                regionPath.isNotEmpty() -> "$selectedCountryLabel  ›  ${regionPath.joinToString("  ›  ") { it.name }}"
                else -> selectedCountryLabel
            },
            fontSize = 17.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF182A35)
        )
        Text(stringResource(R.string.admin_coverage_note), fontSize = 11.sp, color = Color.Gray)
        Spacer(Modifier.height(8.dp))

        if (selectedCountry == null) {
            if (globalBoundaryGeoJson != null && countries.isNotEmpty()) {
                AdminBoundaryMap(
                    geoJson = globalBoundaryGeoJson!!,
                    idProperty = "shapeGroup",
                    fitBounds = false,
                    modifier = Modifier.fillMaxWidth().height(235.dp),
                    languageTag = languageTag
                ) { shapeId, shapeName ->
                    countries.firstOrNull { it.iso3.equals(shapeId, true) || it.name.equals(shapeName, true) }?.let { openCountry(it) }
                }
                Text(
                    stringResource(R.string.admin_global_composite_note),
                    fontSize = 10.sp, color = Color.Gray
                )
            }
            OutlinedTextField(
                value = query, onValueChange = { query = it }, modifier = Modifier.fillMaxWidth(),
                singleLine = true, placeholder = { Text(stringResource(R.string.admin_search_country)) }
            )
        }

        if (loading) {
            LinearProgressIndicator(Modifier.fillMaxWidth())
            Text(stringResource(R.string.admin_loading), fontSize = 12.sp, color = Color.Gray)
        }
        if (error.isNotBlank()) {
            Text(stringResource(R.string.admin_error, error), color = MaterialTheme.colorScheme.error, fontSize = 12.sp)
        }
        if (notice.isNotBlank()) {
            Text(stringResource(if (notice == "empty_region") R.string.admin_no_children else R.string.admin_no_subdivisions), color = Color.Gray, fontSize = 12.sp)
        }

        activeLayer?.let { layer ->
            Card(Modifier.fillMaxWidth().padding(vertical = 6.dp), colors = CardDefaults.cardColors(containerColor = Color.White)) {
                Column(Modifier.padding(10.dp)) {
                    Text(stringResource(R.string.admin_level, layer.level), fontWeight = FontWeight.Bold, color = Color(0xFF1F6670))
                    if (layer.year.isNotBlank()) Text(stringResource(R.string.admin_year, layer.year), fontSize = 11.sp, color = Color.Gray)
                    if (layer.source.isNotBlank()) Text(stringResource(R.string.admin_source, layer.source), fontSize = 11.sp, color = Color.Gray)
                    if (layer.license.isNotBlank()) Text(stringResource(R.string.admin_license, layer.license), fontSize = 11.sp, color = Color.Gray)
                }
            }
        }

        if (selectedCountry != null) {
            Card(
                Modifier.fillMaxWidth().padding(vertical = 5.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White)
            ) {
                Column(Modifier.fillMaxWidth().padding(11.dp)) {
                    Text(stringResource(R.string.population_title), fontWeight = FontWeight.Bold, color = Color(0xFF1F6670))
                    when {
                        populationLoading -> Text(stringResource(R.string.population_loading), fontSize = 12.sp, color = Color.Gray)
                        population != null -> {
                            val summary = population!!
                            val integerFormat = NumberFormat.getIntegerInstance(currentLocale)
                            val densityFormat = NumberFormat.getNumberInstance(currentLocale).apply { maximumFractionDigits = 1 }
                            Text(stringResource(R.string.population_total, integerFormat.format(summary.totalPopulation)), fontSize = 12.sp, color = Color(0xFF182A35))
                            Text(stringResource(R.string.population_density, densityFormat.format(summary.density)), fontSize = 12.sp, color = Color(0xFF182A35))
                            Text(stringResource(R.string.population_year, summary.year), fontSize = 11.sp, color = Color.Gray)
                            Text(stringResource(R.string.population_source, summary.source), fontSize = 10.sp, color = Color.Gray)
                        }
                        populationFailed -> Text(stringResource(R.string.population_unavailable), fontSize = 12.sp, color = Color.Gray)
                    }
                }
            }
        }

        if (selectedCountry != null && boundaryGeoJson != null) {
            AdminBoundaryMap(
                geoJson = boundaryGeoJson!!,
                modifier = Modifier.fillMaxWidth().height(220.dp),
                selectedFeatureId = selectedFeature?.shapeId,
                languageTag = languageTag
            ) { shapeId, shapeName ->
                selectedFeature = rowsByShapeId[shapeId] ?: rows.firstOrNull { it.name == shapeName }
            }
        }

        selectedFeature?.let { feature ->
            Card(
                Modifier.fillMaxWidth().padding(vertical = 5.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF3DC))
            ) {
                Column(Modifier.fillMaxWidth().padding(12.dp)) {
                    Text(stringResource(R.string.admin_selected_region, feature.name), fontWeight = FontWeight.Bold, color = Color(0xFF70470E))
                    Text(stringResource(R.string.admin_feature_ids, feature.shapeId.ifBlank { "—" }, feature.parentId.ifBlank { "—" }), fontSize = 10.sp, color = Color.Gray)
                    if ((activeLayer?.level ?: 5) < 5) {
                        Button(
                            onClick = { openRegion(feature) },
                            modifier = Modifier.padding(top = 6.dp)
                        ) { Text(stringResource(R.string.admin_open_selected)) }
                    }
                }
            }
        }

        LazyColumn(verticalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.weight(1f)) {
            if (selectedCountry == null) {
                items(countries.filter {
                    it.name.contains(query.trim(), true) ||
                        (localizedNames[it.iso3] ?: it.name).contains(query.trim(), true) ||
                        it.iso3.contains(query.trim(), true)
                }) { country ->
                    Card(Modifier.fillMaxWidth().clickable { openCountry(country) }, colors = CardDefaults.cardColors(containerColor = Color.White)) {
                        Row(Modifier.fillMaxWidth().padding(13.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                            Column(Modifier.weight(1f)) {
                                Text(localizedNames[country.iso3] ?: country.name, color = Color(0xFF182A35), fontWeight = FontWeight.Medium)
                                Text(country.iso3, color = Color.Gray, fontSize = 11.sp)
                            }
                            Text("›", color = Color(0xFF1F6670), fontSize = 22.sp)
                        }
                    }
                }
            } else {
                items(rows) { feature ->
                    Card(
                        Modifier.fillMaxWidth().clickable { selectedFeature = feature },
                        colors = CardDefaults.cardColors(containerColor = if (selectedFeature?.shapeId == feature.shapeId) Color(0xFFFFF3DC) else Color.White)
                    ) {
                        Row(Modifier.fillMaxWidth().padding(13.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                            Text(feature.name, color = Color(0xFF182A35), modifier = Modifier.weight(1f))
                            if ((activeLayer?.level ?: 5) < 5) Text("›", color = Color(0xFF1F6670), fontSize = 22.sp)
                        }
                    }
                }
            }
        }
        Text(stringResource(R.string.admin_attribution), color = Color.Gray, fontSize = 10.sp, modifier = Modifier.padding(top = 6.dp))
    }
}
