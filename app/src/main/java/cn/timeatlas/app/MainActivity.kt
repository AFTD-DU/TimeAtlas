package cn.timeatlas.app

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.app.AppCompatDelegate
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.ui.draw.clip
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.os.LocaleListCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.maplibre.android.MapLibre
import org.maplibre.android.camera.CameraUpdateFactory
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.maps.MapView
import org.maplibre.android.maps.MapLibreMap
import org.maplibre.android.maps.Style
import java.net.HttpURLConnection
import java.net.URLEncoder
import java.net.URL
import java.util.Locale

private val Ink = Color(0xFF182A35)
private val Sea = Color(0xFF1F6670)
private val Paper = Color(0xFFF4F2EC)
private val Gold = Color(0xFFC19A58)
private const val APP_VERSION = "0.9.4"

data class PlaceResult(val name: String, val latitude: Double, val longitude: Double, val categoryRes: Int)
data class AppLanguage(val tag: String, val name: String)
private val languages = listOf(
    AppLanguage("zh-CN", "简体中文"), AppLanguage("en", "English"),
    AppLanguage("de", "Deutsch"), AppLanguage("fr", "Français"),
    AppLanguage("es", "Español"), AppLanguage("ja", "日本語"),
    AppLanguage("ko", "한국어"), AppLanguage("ms", "Bahasa Melayu")
)

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        MapLibre.getInstance(applicationContext)
        setContent { TimeAtlasApp() }
    }
}

@Composable
private fun TimeAtlasApp() {
    var page by remember { mutableStateOf("map") }
    var query by remember { mutableStateOf("") }
    var searching by remember { mutableStateOf(false) }
    var results by remember { mutableStateOf(emptyList<PlaceResult>()) }
    var message by remember { mutableStateOf("") }
    var map by remember { mutableStateOf<MapLibreMap?>(null) }
    var selected by remember { mutableStateOf<PlaceResult?>(null) }
    var lastSearch by remember { mutableLongStateOf(0L) }
    var terrainEnabled by remember { mutableStateOf(false) }
    var waterEnabled by remember { mutableStateOf(true) }
    var climateText by remember { mutableStateOf("") }
    var climateLoading by remember { mutableStateOf(false) }
    var elevationText by remember { mutableStateOf("") }
    var elevationLoading by remember { mutableStateOf(false) }
    var populationText by remember { mutableStateOf("") }
    var populationLoading by remember { mutableStateOf(false) }
    var populationYear by remember { mutableIntStateOf(2025) }
    var populationYearMenu by remember { mutableStateOf(false) }
    var hydroEnabled by remember { mutableStateOf(false) }
    var lakesEnabled by remember { mutableStateOf(false) }
    var ghslEnabled by remember { mutableStateOf(false) }
    var ghslYear by remember { mutableIntStateOf(2020) }
    var ghslOpacity by remember { mutableFloatStateOf(0.72f) }
    var languageEnabled by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val context = LocalContext.current
    val networkPreferences = remember { context.getSharedPreferences("timeatlas_network", 0) }
    var networkMode by remember {
        mutableStateOf(NetworkMode.fromStoredValue(networkPreferences.getString("mode", null)))
    }
    val currentTag = AppCompatDelegate.getApplicationLocales().toLanguageTags()
        .ifBlank { Locale.getDefault().toLanguageTag() }
    val useNavigationRail = LocalConfiguration.current.screenWidthDp >= 600
    val navigationItems = listOf(
        Triple("map", R.string.nav_map, Icons.Filled.Public),
        Triple("layers", R.string.nav_layers, Icons.Filled.Layers),
        Triple("data", R.string.nav_data, Icons.Filled.Storage),
        Triple("timeline", R.string.nav_timeline, Icons.Filled.Timeline),
        Triple("encyclopedia", R.string.nav_encyclopedia, Icons.Filled.MenuBook),
        Triple("settings", R.string.nav_settings, Icons.Filled.Settings)
    )
    val selectedLanguage = languages.firstOrNull {
        currentTag.equals(it.tag, true) || currentTag.startsWith(it.tag.substringBefore('-'), true)
    }?.tag ?: "zh-CN"

    fun locate(place: PlaceResult) {
        selected = place
        elevationText = ""
        map?.animateCamera(CameraUpdateFactory.newLatLngZoom(LatLng(place.latitude, place.longitude), 6.0), 900)
        results = emptyList()
        message = context.getString(R.string.located, place.name)
    }

    MaterialTheme(colorScheme = lightColorScheme(primary = Sea, secondary = Gold, background = Paper, surface = Color.White, onPrimary = Color.White, onSurface = Ink)) {
        Scaffold(
            containerColor = Paper,
            bottomBar = {
                if (!useNavigationRail) {
                    NavigationBar(containerColor = Color.White, tonalElevation = 8.dp) {
                        navigationItems.forEach { tab ->
                            NavigationBarItem(
                                selected = page == tab.first,
                                onClick = { page = tab.first },
                                icon = { Icon(tab.third, contentDescription = null, modifier = Modifier.size(21.dp)) },
                                label = { Text(stringResource(tab.second), fontSize = 10.sp, maxLines = 1) },
                                colors = NavigationBarItemDefaults.colors(
                                    selectedIconColor = Sea,
                                    selectedTextColor = Sea,
                                    indicatorColor = Color(0xFFE5F0ED),
                                    unselectedIconColor = Color(0xFF89969A),
                                    unselectedTextColor = Color(0xFF89969A)
                                )
                            )
                        }
                    }
                }
            }
        ) { padding ->
            Row(Modifier.fillMaxSize().padding(padding)) {
                if (useNavigationRail) {
                    NavigationRail(containerColor = Color.White, header = {
                        Icon(Icons.Filled.Public, contentDescription = null, tint = Sea, modifier = Modifier.padding(vertical = 12.dp).size(25.dp))
                    }) {
                        navigationItems.forEach { tab ->
                            NavigationRailItem(
                                selected = page == tab.first,
                                onClick = { page = tab.first },
                                icon = { Icon(tab.third, contentDescription = null, modifier = Modifier.size(21.dp)) },
                                label = { Text(stringResource(tab.second), fontSize = 10.sp, maxLines = 1) },
                                alwaysShowLabel = true,
                                colors = NavigationRailItemDefaults.colors(
                                    selectedIconColor = Sea,
                                    selectedTextColor = Sea,
                                    indicatorColor = Color(0xFFE5F0ED),
                                    unselectedIconColor = Color(0xFF89969A),
                                    unselectedTextColor = Color(0xFF89969A)
                                )
                            )
                        }
                    }
                }
                Column(Modifier.weight(1f).fillMaxHeight()) {
                    Header()
                when (page) {
                    "map" -> {
                        Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically) {
                            OutlinedTextField(
                                value = query,
                                onValueChange = { query = it },
                                modifier = Modifier.weight(1f),
                                placeholder = { Text(stringResource(R.string.search_hint), fontSize = 13.sp) },
                                leadingIcon = { Icon(Icons.Filled.Search, contentDescription = null, tint = Sea) },
                                singleLine = true,
                                shape = RoundedCornerShape(17.dp),
                                colors = OutlinedTextFieldDefaults.colors(
                                    unfocusedContainerColor = Color.White,
                                    focusedContainerColor = Color.White,
                                    unfocusedBorderColor = Color(0xFFE1E8E5),
                                    focusedBorderColor = Sea
                                )
                            )
                            Spacer(Modifier.width(9.dp))
                            Button(
                                enabled = query.isNotBlank() && !searching,
                                onClick = {
                                    scope.launch {
                                        searching = true
                                        message = ""
                                        results = emptyList()
                                        try {
                                            val wait = (1100L - (System.currentTimeMillis() - lastSearch)).coerceAtLeast(0L)
                                            if (wait > 0) delay(wait)
                                            lastSearch = System.currentTimeMillis()
                                            results = searchPlaces(query.trim(), selectedLanguage, networkMode)
                                            if (results.isEmpty()) message = context.getString(R.string.no_results)
                                        } catch (_: Exception) {
                                            message = context.getString(R.string.search_failed)
                                        } finally { searching = false }
                                    }
                                },
                                shape = RoundedCornerShape(16.dp),
                                contentPadding = PaddingValues(horizontal = 15.dp, vertical = 15.dp)
                            ) {
                                Icon(Icons.Filled.Search, contentDescription = null, modifier = Modifier.size(18.dp))
                                Spacer(Modifier.width(5.dp))
                                Text(if (searching) stringResource(R.string.searching) else stringResource(R.string.search), fontSize = 13.sp)
                            }
                        }
                        Box(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 8.dp)) {
                            MapPanel(languageTag = selectedLanguage, networkMode = networkMode, terrainEnabled = terrainEnabled, waterEnabled = waterEnabled, hydroEnabled = hydroEnabled, ghslEnabled = ghslEnabled, ghslYear = ghslYear, ghslOpacity = ghslOpacity, lakesEnabled = lakesEnabled, languageEnabled = languageEnabled) { ready ->
                                map = ready
                                selected?.let { ready.animateCamera(CameraUpdateFactory.newLatLngZoom(LatLng(it.latitude, it.longitude), 6.0)) }
                            }
                            Column(Modifier.align(Alignment.TopEnd).padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                SmallFloatingActionButton(onClick = { page = "layers" }, containerColor = Color.White, contentColor = Sea) {
                                    Text(stringResource(R.string.layers_button))
                                }
                                SmallFloatingActionButton(onClick = {
                                    map?.animateCamera(CameraUpdateFactory.newLatLngZoom(LatLng(20.0, 0.0), 1.5))
                                }, containerColor = Color.White, contentColor = Sea) { Text("◎") }
                                SmallFloatingActionButton(onClick = { page = "admin" }, containerColor = Color.White, contentColor = Sea) { Text(stringResource(R.string.admin_shortcut), fontSize = 10.sp) }
                            }
                            if (results.isNotEmpty()) {
                                Card(Modifier.align(Alignment.TopCenter).fillMaxWidth().padding(8.dp),
                                    colors = CardDefaults.cardColors(containerColor = Color.White),
                                    elevation = CardDefaults.cardElevation(defaultElevation = 6.dp)) {
                                    Column(Modifier.padding(10.dp)) {
                                        Text(stringResource(R.string.search_results), color = Sea, fontWeight = FontWeight.Bold)
                                        results.forEach { place ->
                                            Column(Modifier.fillMaxWidth().clickable { locate(place) }.padding(vertical = 9.dp)) {
                                                Text(place.name, color = Ink, fontWeight = FontWeight.Medium, fontSize = 13.sp)
                                                Text(stringResource(place.categoryRes), color = Color.Gray, fontSize = 11.sp)
                                            }
                                            HorizontalDivider(color = Color(0xFFECEBE6))
                                        }
                                    }
                                }
                            }
                            Surface(Modifier.align(Alignment.BottomCenter).fillMaxWidth().padding(10.dp),
                                shape = RoundedCornerShape(16.dp), color = Color.White.copy(alpha = 0.95f), shadowElevation = 4.dp) {
                                Column(Modifier.padding(13.dp)) {
                                    Text(selected?.name ?: stringResource(R.string.world_map), color = Sea, fontWeight = FontWeight.Bold)
                                    Text(message.ifBlank { stringResource(R.string.map_help) }, color = Ink, fontSize = 12.sp)
                                    Text(stringResource(R.string.map_attribution), color = Color.Gray, fontSize = 10.sp)
                                    if (lakesEnabled) Text(stringResource(R.string.layer_lakes_attribution), color = Color.Gray, fontSize = 10.sp)
                                    if (languageEnabled) Text(stringResource(R.string.language_attribution), color = Color.Gray, fontSize = 10.sp)
                                    if (ghslEnabled) {
                                        Spacer(Modifier.height(6.dp))
                                        Text("${stringResource(R.string.layer_ghsl_year)} · $ghslYear", color = Sea, fontWeight = FontWeight.SemiBold, fontSize = 11.sp)
                                        Box(Modifier.fillMaxWidth().height(8.dp).clip(RoundedCornerShape(8.dp)).background(Brush.horizontalGradient(listOf(Color(0xFFFFF5D2), Color(0xFFFDAE61), Color(0xFFD73027), Color(0xFF67001F)))))
                                        Text(stringResource(R.string.layer_ghsl_desc), color = Color.Gray, fontSize = 10.sp, lineHeight = 13.sp)
                                    }
                                    if (selected != null) {
                                        Spacer(Modifier.height(7.dp))
                                        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                            Text(stringResource(R.string.population_point_title), color = Sea, fontWeight = FontWeight.SemiBold, fontSize = 12.sp)
                                            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                                                Text(stringResource(R.string.population_point_year), color = Ink, fontSize = 11.sp, modifier = Modifier.weight(1f))
                                                Box {
                                                    OutlinedButton(onClick = { populationYearMenu = true }, contentPadding = PaddingValues(horizontal = 10.dp, vertical = 5.dp)) { Text(populationYear.toString(), fontSize = 11.sp) }
                                                    DropdownMenu(expanded = populationYearMenu, onDismissRequest = { populationYearMenu = false }) {
                                                        (2015..2030).forEach { year -> DropdownMenuItem(text = { Text(year.toString()) }, onClick = { populationYear = year; populationText = ""; populationYearMenu = false }) }
                                                    }
                                                }
                                            }
                                            Button(modifier = Modifier.fillMaxWidth(), enabled = !populationLoading, onClick = {
                                                val place = selected ?: return@Button
                                                scope.launch {
                                                    populationLoading = true
                                                    populationText = ""
                                                    try {
                                                        val cell = fetchPopulationAtPoint(place.latitude, place.longitude, populationYear, networkMode)
                                                        val people = String.format(Locale.getDefault(), "%,.2f", cell.population)
                                                        val area = String.format(Locale.getDefault(), "%.4f", cell.areaKm2)
                                                        val region = listOfNotNull(cell.country, cell.unit).distinct().joinToString(" · ").ifBlank { "WorldPop" }
                                                        populationText = context.getString(R.string.population_point_result, cell.year, people, area, region)
                                                    } catch (_: Exception) { populationText = context.getString(R.string.population_point_error) }
                                                    finally { populationLoading = false }
                                                }
                                            }, contentPadding = PaddingValues(horizontal = 10.dp, vertical = 7.dp)) {
                                                Text(if (populationLoading) stringResource(R.string.population_point_loading) else stringResource(R.string.population_point_button), fontSize = 11.sp)
                                            }
                                            if (populationText.isNotBlank()) Text(populationText, color = Ink, fontSize = 11.sp)
                                            Text(stringResource(R.string.population_point_disclaimer), color = Color.Gray, fontSize = 10.sp)

                                            Button(modifier = Modifier.fillMaxWidth(), enabled = !elevationLoading, onClick = {
                                                val place = selected ?: return@Button
                                                scope.launch {
                                                    elevationLoading = true
                                                    elevationText = ""
                                                    try {
                                                        val metres = fetchCopernicusElevation(place.latitude, place.longitude)
                                                        elevationText = context.getString(R.string.elevation_result, String.format(Locale.getDefault(), "%,.1f", metres))
                                                    } catch (_: Exception) {
                                                        elevationText = context.getString(R.string.elevation_error)
                                                    } finally { elevationLoading = false }
                                                }
                                            }, contentPadding = PaddingValues(horizontal = 10.dp, vertical = 7.dp)) {
                                                Text(if (elevationLoading) stringResource(R.string.elevation_loading) else stringResource(R.string.elevation_button), fontSize = 11.sp)
                                            }
                                            if (elevationText.isNotBlank()) Text(elevationText, color = Ink, fontSize = 11.sp)
                                            Text(stringResource(R.string.elevation_attribution), color = Color.Gray, fontSize = 10.sp)
                                        }
                                        Spacer(Modifier.height(5.dp))
                                        Button(enabled = !climateLoading, onClick = {
                                            val place = selected ?: return@Button
                                            scope.launch {
                                                climateLoading = true
                                                climateText = ""
                                                try {
                                                    val climate = fetchClimate(place.latitude, place.longitude, networkMode)
                                                    val number = { value: Double? -> value?.let { String.format(Locale.getDefault(), "%.1f", it) } ?: "—" }
                                                    climateText = context.getString(R.string.climate_summary,
                                                        number(climate.temperature), number(climate.humidity),
                                                        number(climate.windSpeed), number(climate.precipitation))
                                                } catch (_: Exception) {
                                                    climateText = context.getString(R.string.climate_error)
                                                } finally { climateLoading = false }
                                            }
                                        }, contentPadding = PaddingValues(horizontal = 12.dp, vertical = 7.dp)) {
                                            Text(if (climateLoading) stringResource(R.string.climate_loading) else stringResource(R.string.climate_button), fontSize = 12.sp)
                                        }
                                        if (climateText.isNotBlank()) Text(climateText, color = Ink, fontSize = 11.sp)
                                    }
                                }
                            }
                        }
                    }
                    "layers" -> LayerPage(
                        terrainEnabled = terrainEnabled,
                        waterEnabled = waterEnabled,
                        hydroEnabled = hydroEnabled,
                        lakesEnabled = lakesEnabled,
                        ghslEnabled = ghslEnabled,
                        ghslYear = ghslYear,
                        ghslOpacity = ghslOpacity,
                        languageEnabled = languageEnabled,
                        onTerrainChanged = { terrainEnabled = it },
                        onWaterChanged = { waterEnabled = it },
                        onHydroChanged = { hydroEnabled = it },
                        onLakesChanged = { lakesEnabled = it },
                        onGhslChanged = { ghslEnabled = it },
                        onGhslYearChanged = { ghslYear = it },
                        onGhslOpacityChanged = { ghslOpacity = it },
                        onLanguageChanged = { languageEnabled = it }
                    )
                    "data" -> DataCatalogScreen(networkMode)
                    "timeline" -> HistoricalTimelinePage()
                    "admin" -> GlobalAdminExplorer(languageTag = selectedLanguage, onClose = { page = "map" })
                    "encyclopedia" -> EncyclopediaPage(selectedLanguage)
                    else -> SettingsPage(
                        selectedLanguage = selectedLanguage,
                        networkMode = networkMode,
                        onNetworkModeChanged = { mode ->
                            networkMode = mode
                            networkPreferences.edit().putString("mode", mode.storedValue).apply()
                        },
                        onSelect = { tag ->
                            AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags(tag))
                        }
                    )
                }
                }
            }
        }
    }
}

private fun parseCsvRecord(line: String): List<String> {
    val result = mutableListOf<String>()
    val field = StringBuilder()
    var quoted = false
    var index = 0
    while (index < line.length) {
        val char = line[index]
        when {
            char == '"' && quoted && index + 1 < line.length && line[index + 1] == '"' -> { field.append('"'); index++ }
            char == '"' -> quoted = !quoted
            char == ',' && !quoted -> { result.add(field.toString()); field.setLength(0) }
            else -> field.append(char)
        }
        index++
    }
    result.add(field.toString())
    return result
}
private suspend fun fetchGlottologGeoJson(context: android.content.Context, networkMode: NetworkMode): String = withContext(Dispatchers.IO) {
    val cache = java.io.File(context.cacheDir, "timeatlas-glottolog-5.4.geojson")
    val cacheIsFresh = cache.isFile &&
        System.currentTimeMillis() - cache.lastModified() < 30L * 24L * 60L * 60L * 1000L
    if (cacheIsFresh) return@withContext cache.readText()

    // Offline mode must not initiate a network request. Use the last known cache,
    // even when stale; absence of a cache is reported to the caller.
    if (!networkMode.allowsRemoteDataRefresh) {
        if (cache.isFile) return@withContext cache.readText()
        throw IllegalStateException("No cached Glottolog dataset is available in offline mode")
    }

    // Refresh expired cache when possible, but retain the last known dataset if the
    // provider is temporarily unreachable. This is a cache fallback, not a claim
    // that the app has a complete offline map.
    runCatching {
        val connection = URL(NetworkEndpoints.GLOTTOLOG_CSV).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "GET"
            connection.connectTimeout = 15000
            connection.readTimeout = 30000
            connection.setRequestProperty("User-Agent", "TimeAtlas-Android/$APP_VERSION")
            connection.setRequestProperty("Accept", "text/csv")
            val code = connection.responseCode
            if (code !in 200..299) throw IllegalStateException("Glottolog HTTP $code")
            val csv = connection.inputStream.bufferedReader().use { it.readText() }
            val features = JSONArray()
            csv.lineSequence().drop(1).forEach { line ->
                if (line.isBlank()) return@forEach
                val row = parseCsvRecord(line)
                if (row.size < 7 || row[3] != "language") return@forEach
                val lat = row[5].toDoubleOrNull() ?: return@forEach
                val lon = row[6].toDoubleOrNull() ?: return@forEach
                if (lat !in -90.0..90.0 || lon !in -180.0..180.0) return@forEach
                val properties = org.json.JSONObject().put("name", row[1]).put("glottocode", row[0]).put("iso", row[2]).put("macroarea", row[4])
                val geometry = org.json.JSONObject().put("type", "Point").put("coordinates", JSONArray().put(lon).put(lat))
                features.put(org.json.JSONObject().put("type", "Feature").put("geometry", geometry).put("properties", properties))
            }
            val result = org.json.JSONObject().put("type", "FeatureCollection").put("features", features).toString()
            cache.parentFile?.mkdirs()
            cache.writeText(result)
            result
        } finally {
            connection.disconnect()
        }
    }.getOrElse { refreshError ->
        if (cache.isFile) cache.readText() else throw refreshError
    }
}

private data class ClimateSummary(val temperature: Double?, val humidity: Double?, val windSpeed: Double?, val precipitation: Double?)

private suspend fun fetchClimate(latitude: Double, longitude: Double, networkMode: NetworkMode): ClimateSummary = withContext(Dispatchers.IO) {
    check(networkMode.allowsRemoteDataRefresh) { "Climate lookup is unavailable in offline mode" }
    require(latitude in -90.0..90.0 && longitude in -180.0..180.0)
    val endpoint = NetworkEndpoints.nasaPowerClimate(latitude, longitude)
    val connection = URL(endpoint).openConnection() as HttpURLConnection
    try {
        connection.requestMethod = "GET"
        connection.connectTimeout = 12000
        connection.readTimeout = 20000
        connection.setRequestProperty("User-Agent", "TimeAtlas-Android/0.6.0")
        connection.setRequestProperty("Accept", "application/json")
        val code = connection.responseCode
        if (code !in 200..299) throw IllegalStateException("NASA POWER HTTP $code")
        val root = org.json.JSONObject(connection.inputStream.bufferedReader().use { it.readText() })
        val parameters = root.optJSONObject("properties")?.optJSONObject("parameter")
            ?: throw IllegalStateException("NASA POWER parameter data unavailable")
        fun annualMean(key: String): Double? {
            val values = parameters.optJSONObject(key) ?: return null
            val annual = values.optDouble("ANN", Double.NaN)
            if (annual.isFinite()) return annual
            val months = listOf("JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC")
                .mapNotNull { month -> values.optDouble(month, Double.NaN).takeIf { it.isFinite() && it > -900.0 } }
            return months.takeIf { it.isNotEmpty() }?.average()
        }
        ClimateSummary(annualMean("T2M"), annualMean("RH2M"), annualMean("WS10M"), annualMean("IMERG_PRECTOT"))
    } finally { connection.disconnect() }
}

private data class PopulationCell(val population: Double, val areaKm2: Double, val year: Int, val country: String?, val unit: String?)

private suspend fun fetchPopulationAtPoint(latitude: Double, longitude: Double, year: Int, networkMode: NetworkMode): PopulationCell = withContext(Dispatchers.IO) {
    check(networkMode.allowsRemoteDataRefresh) { "Population lookup is unavailable in offline mode" }
    require(latitude in -60.0..84.0 && longitude in -180.0..180.0)
    require(year in 2015..2030)
    val endpoint = NetworkEndpoints.worldPopPoint(latitude, longitude, year)
    val connection = URL(endpoint).openConnection() as HttpURLConnection
    try {
        connection.requestMethod = "GET"
        connection.connectTimeout = 12000
        connection.readTimeout = 20000
        connection.setRequestProperty("User-Agent", "TimeAtlas-Android/$APP_VERSION")
        connection.setRequestProperty("Accept", "application/json")
        val code = connection.responseCode
        if (code !in 200..299) throw IllegalStateException("WorldPop HTTP $code")
        val root = org.json.JSONObject(connection.inputStream.bufferedReader().use { it.readText() })
        if (root.isNull("population")) throw IllegalStateException("No population value for this coordinate")
        val population = root.optDouble("population", Double.NaN)
        val area = root.optDouble("cell_area_km2", Double.NaN)
        if (!population.isFinite() || !area.isFinite()) throw IllegalStateException("Invalid WorldPop point response")
        PopulationCell(population, area, root.optInt("data_year", year), root.optString("country").takeIf { it.isNotBlank() && it != "null" }, root.optString("unit").takeIf { it.isNotBlank() && it != "null" })
    } finally { connection.disconnect() }
}
private suspend fun searchPlaces(keyword: String, languageTag: String, networkMode: NetworkMode): List<PlaceResult> = withContext(Dispatchers.IO) {
    check(networkMode.allowsRemoteDataRefresh) { "Place search is unavailable in offline mode" }
    val q = URLEncoder.encode(keyword, "UTF-8")
    val lang = URLEncoder.encode(languageTag, "UTF-8")
    val connection = URL(NetworkEndpoints.nominatimSearch(q, lang)).openConnection() as HttpURLConnection
    try {
        connection.requestMethod = "GET"
        connection.connectTimeout = 10000
        connection.readTimeout = 12000
        connection.setRequestProperty("User-Agent", "TimeAtlas-Android/$APP_VERSION")
        connection.setRequestProperty("Accept", "application/json")
        val array = JSONArray(connection.inputStream.bufferedReader().use { it.readText() })
        (0 until array.length()).mapNotNull { i ->
            val item = array.optJSONObject(i) ?: return@mapNotNull null
            val lat = item.optString("lat").toDoubleOrNull() ?: return@mapNotNull null
            val lon = item.optString("lon").toDoubleOrNull() ?: return@mapNotNull null
            val placeType = item.optString("addresstype").ifBlank { item.optString("type") }
            val category = when (placeType) {
                "country" -> R.string.category_country
                "state", "county", "administrative", "province", "region", "district" -> R.string.category_region
                "city", "municipality", "borough" -> R.string.category_city
                "town", "village", "hamlet", "suburb", "isolated_dwelling" -> R.string.category_settlement
                "river", "lake", "water" -> R.string.category_water
                "peak", "mountain" -> R.string.category_mountain
                "place" -> R.string.category_place
                else -> R.string.category_other
            }
            PlaceResult(item.optString("display_name", keyword).split(",").take(3).joinToString(" · "), lat, lon, category)
        }
    } finally { connection.disconnect() }
}

@Composable
private fun Header() {
    Row(
        Modifier.fillMaxWidth()
            .background(Brush.horizontalGradient(listOf(Ink, Color(0xFF24515A))))
            .padding(horizontal = 18.dp, vertical = 13.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Surface(modifier = Modifier.size(42.dp), shape = CircleShape, color = Color.White.copy(alpha = 0.12f)) {
            Box(contentAlignment = Alignment.Center) {
                Icon(Icons.Filled.Public, contentDescription = null, tint = Gold, modifier = Modifier.size(25.dp))
            }
        }
        Spacer(Modifier.width(12.dp))
        Column {
            Text(stringResource(R.string.app_name), color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold, letterSpacing = 0.2.sp)
            Text(stringResource(R.string.tagline), color = Color(0xFFD5E0DE), fontSize = 11.sp)
        }
        Spacer(Modifier.weight(1f))
        Surface(shape = RoundedCornerShape(50), color = Color.White.copy(alpha = 0.12f)) {
            Text("V$APP_VERSION", modifier = Modifier.padding(horizontal = 10.dp, vertical = 6.dp),
                color = Color(0xFFF0D6A4), fontSize = 10.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 0.6.sp)
        }
    }
}

@Composable
private fun MapPanel(
    languageTag: String,
    networkMode: NetworkMode,
    terrainEnabled: Boolean,
    waterEnabled: Boolean,
    hydroEnabled: Boolean,
    ghslEnabled: Boolean,
    ghslYear: Int,
    ghslOpacity: Float,
    lakesEnabled: Boolean,
    languageEnabled: Boolean,
    onMapReady: (MapLibreMap) -> Unit
) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val latestOnMapReady by rememberUpdatedState(onMapReady)
    val mapView = remember { MapView(context).also { it.onCreate(Bundle()) } }
    var mapLibreMap by remember { mutableStateOf<MapLibreMap?>(null) }
    var styleReady by remember { mutableStateOf(false) }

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
        onDispose { lifecycle.removeObserver(observer); mapView.onDestroy() }
    }
    AndroidView(factory = { mapView }, modifier = Modifier.fillMaxSize().clip(RoundedCornerShape(22.dp)))

    LaunchedEffect(mapView) {
        mapView.getMapAsync { map ->
            mapLibreMap = map
            map.setStyle(Style.Builder().fromUri(NetworkEndpoints.MAP_STYLE)) { style ->
                applyLocalizedMapLabels(style, languageTag)
                applyMapLayerVisibility(style, terrainEnabled, waterEnabled, hydroEnabled, ghslEnabled, ghslYear, ghslOpacity, lakesEnabled)
                map.cameraPosition = org.maplibre.android.camera.CameraPosition.Builder()
                    .target(LatLng(20.0, 0.0)).zoom(1.5).build()
                styleReady = true
                latestOnMapReady(map)
            }
        }
    }
    LaunchedEffect(mapLibreMap, styleReady, languageTag, terrainEnabled, waterEnabled, hydroEnabled, ghslEnabled, ghslYear, ghslOpacity, lakesEnabled, languageEnabled, networkMode) {
        if (!styleReady) return@LaunchedEffect
        val style = mapLibreMap?.style ?: return@LaunchedEffect
        applyLocalizedMapLabels(style, languageTag)
        applyMapLayerVisibility(style, terrainEnabled, waterEnabled, hydroEnabled, ghslEnabled, ghslYear, ghslOpacity, lakesEnabled)
        if (languageEnabled) runCatching {
            val geoJson = fetchGlottologGeoJson(context.applicationContext, networkMode)
            applyGlottologLanguagePoints(style, true, geoJson)
        }.onFailure { applyGlottologLanguagePoints(style, false) }
        else applyGlottologLanguagePoints(style, false)
    }
}

@Composable
private fun LayerPage(
    terrainEnabled: Boolean,
    waterEnabled: Boolean,
    hydroEnabled: Boolean,
    ghslEnabled: Boolean,
    ghslYear: Int,
    ghslOpacity: Float,
    lakesEnabled: Boolean,
    languageEnabled: Boolean,
    onTerrainChanged: (Boolean) -> Unit,
    onWaterChanged: (Boolean) -> Unit,
    onHydroChanged: (Boolean) -> Unit,
    onLakesChanged: (Boolean) -> Unit,
    onGhslChanged: (Boolean) -> Unit,
    onGhslYearChanged: (Int) -> Unit,
    onGhslOpacityChanged: (Float) -> Unit,
    onLanguageChanged: (Boolean) -> Unit
) {
    Column(
        Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 14.dp).verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(stringResource(R.string.layers_title), fontSize = 25.sp, fontWeight = FontWeight.Bold, color = Ink)
            Text(stringResource(R.string.layers_note), color = Color(0xFF68777A), fontSize = 12.sp, lineHeight = 17.sp)
        }
        LayerSectionHeader(stringResource(R.string.layer_group_basemap))
        LayerInfoCard(stringResource(R.string.layer_modern), stringResource(R.string.layer_modern_desc),
            stringResource(R.string.layer_status_base), Icons.Filled.Public, highlighted = true)

        LayerSectionHeader(stringResource(R.string.layer_group_nature))
        LayerSwitchCard(stringResource(R.string.layer_terrain), stringResource(R.string.layer_terrain_desc),
            if (terrainEnabled) stringResource(R.string.layer_status_on) else stringResource(R.string.layer_status_available),
            Icons.Filled.Landscape, terrainEnabled, onTerrainChanged)
        LayerSwitchCard(stringResource(R.string.layer_water), stringResource(R.string.layer_water_desc),
            if (waterEnabled) stringResource(R.string.layer_status_on) else stringResource(R.string.layer_status_available),
            Icons.Filled.Water, waterEnabled, onWaterChanged)
        LayerSwitchCard(stringResource(R.string.layer_hydro), stringResource(R.string.layer_hydro_desc),
            stringResource(R.string.layer_status_reference), Icons.Filled.Waves, hydroEnabled, onHydroChanged)
        LayerSwitchCard(stringResource(R.string.layer_lakes), stringResource(R.string.layer_lakes_desc),
            stringResource(R.string.layer_status_preview), Icons.Filled.Water, lakesEnabled, onLakesChanged)

        LayerSectionHeader(stringResource(R.string.layer_group_population))
        LayerSwitchCard(stringResource(R.string.layer_ghsl), stringResource(R.string.layer_ghsl_desc),
            stringResource(R.string.layer_status_preview), Icons.Filled.Groups, ghslEnabled, onGhslChanged)
        var ghslYearMenu by remember { mutableStateOf(false) }
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.layer_ghsl_year), color = Ink, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                Text(stringResource(R.string.layer_ghsl_year_desc), color = Color(0xFF68777A), fontSize = 11.sp)
            }
            Box {
                OutlinedButton(onClick = { ghslYearMenu = true }) { Text(ghslYear.toString()) }
                DropdownMenu(expanded = ghslYearMenu, onDismissRequest = { ghslYearMenu = false }) {
                    listOf(1975, 2000, 2010, 2020).forEach { epoch ->
                        DropdownMenuItem(text = { Text(epoch.toString()) }, onClick = {
                            onGhslYearChanged(epoch)
                            ghslYearMenu = false
                        })
                    }
                }
            }
        }
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(stringResource(R.string.layer_ghsl), color = Ink, fontSize = 12.sp, modifier = Modifier.weight(1f))
            Text("${(ghslOpacity * 100).toInt()}%", color = Sea, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
        }
        Slider(value = ghslOpacity, onValueChange = onGhslOpacityChanged, valueRange = 0.15f..1.0f)
        LayerInfoCard(stringResource(R.string.layer_population), stringResource(R.string.layer_population_desc),
            stringResource(R.string.layer_status_point), Icons.Filled.People)

        LayerSectionHeader(stringResource(R.string.layer_group_human))
        LayerSwitchCard(stringResource(R.string.layer_language), stringResource(R.string.layer_language_desc),
            stringResource(R.string.layer_status_reference), Icons.Filled.Translate, languageEnabled, onLanguageChanged)
        LayerInfoCard(stringResource(R.string.layer_ethnic), stringResource(R.string.layer_ethnic_desc),
            stringResource(R.string.layer_status_planned), Icons.Filled.Groups)
        LayerInfoCard(stringResource(R.string.layer_history), stringResource(R.string.layer_history_desc),
            stringResource(R.string.layer_status_planned), Icons.Filled.HistoryEdu)
        Spacer(Modifier.height(6.dp))
    }
}

@Composable
private fun LayerSectionHeader(title: String) {
    Row(Modifier.fillMaxWidth().padding(top = 5.dp, bottom = 1.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(title, color = Ink, fontSize = 14.sp, fontWeight = FontWeight.Bold)
        Spacer(Modifier.width(10.dp))
        HorizontalDivider(Modifier.weight(1f), color = Color(0xFFDCE4E0))
    }
}

@Composable
private fun LayerInfoCard(
    title: String, description: String, status: String, icon: ImageVector, highlighted: Boolean = false
) {
    Card(
        modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(19.dp),
        colors = CardDefaults.cardColors(containerColor = if (highlighted) Color(0xFFEAF1EE) else Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
    ) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 13.dp), verticalAlignment = Alignment.CenterVertically) {
            Surface(Modifier.size(42.dp), shape = RoundedCornerShape(14.dp), color = if (highlighted) Color.White else Color(0xFFF1F4F2)) {
                Box(contentAlignment = Alignment.Center) {
                    Icon(icon, contentDescription = null, tint = Sea, modifier = Modifier.size(22.dp))
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(title, fontWeight = FontWeight.SemiBold, color = Ink, fontSize = 14.sp)
                Text(description, fontSize = 11.sp, color = Color(0xFF68777A), lineHeight = 15.sp)
                Surface(shape = RoundedCornerShape(50), color = Color(0xFFE7ECE9)) {
                    Text(status, Modifier.padding(horizontal = 8.dp, vertical = 3.dp), fontSize = 9.sp, color = Sea, fontWeight = FontWeight.SemiBold)
                }
            }
        }
    }
}

@Composable
private fun LayerSwitchCard(
    title: String, description: String, status: String, icon: ImageVector,
    checked: Boolean, onCheckedChange: (Boolean) -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(19.dp),
        colors = CardDefaults.cardColors(containerColor = if (checked) Color(0xFFEAF1EE) else Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
    ) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 13.dp), verticalAlignment = Alignment.CenterVertically) {
            Surface(Modifier.size(42.dp), shape = RoundedCornerShape(14.dp), color = if (checked) Color.White else Color(0xFFF1F4F2)) {
                Box(contentAlignment = Alignment.Center) {
                    Icon(icon, contentDescription = null, tint = Sea, modifier = Modifier.size(22.dp))
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(title, fontWeight = FontWeight.SemiBold, color = Ink, fontSize = 14.sp)
                Text(description, fontSize = 11.sp, color = Color(0xFF68777A), lineHeight = 15.sp)
                Surface(shape = RoundedCornerShape(50), color = if (checked) Color(0xFFD8E9E1) else Color(0xFFE7ECE9)) {
                    Text(status, Modifier.padding(horizontal = 8.dp, vertical = 3.dp), fontSize = 9.sp, color = Sea, fontWeight = FontWeight.SemiBold)
                }
            }
            Spacer(Modifier.width(8.dp))
            Switch(checked = checked, onCheckedChange = onCheckedChange)
        }
    }
}

@Composable
private fun EncyclopediaPage(languageTag: String) {
    var showAdminExplorer by remember { mutableStateOf(false) }
    if (showAdminExplorer) {
        GlobalAdminExplorer(languageTag = languageTag, onClose = { showAdminExplorer = false })
        return
    }
    val entries = listOf(
        R.string.ency_country to R.string.ency_country_desc, R.string.ency_nature to R.string.ency_nature_desc,
        R.string.ency_people to R.string.ency_people_desc, R.string.ency_history to R.string.ency_history_desc,
        R.string.ency_sources to R.string.ency_sources_desc
    )
    Column(Modifier.fillMaxSize().padding(20.dp)) {
        Text(stringResource(R.string.ency_title), fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.ency_subtitle), color = Color.Gray)
        Spacer(Modifier.height(12.dp))
        Card(Modifier.fillMaxWidth().clickable { showAdminExplorer = true }, colors = CardDefaults.cardColors(containerColor = Color(0xFFE1ECE8))) {
            Column(Modifier.fillMaxWidth().padding(16.dp)) {
                Text(stringResource(R.string.admin_entry_title), fontWeight = FontWeight.Bold, color = Sea)
                Text(stringResource(R.string.admin_entry_desc), color = Ink, fontSize = 12.sp)
            }
        }
        Spacer(Modifier.height(14.dp))
        entries.forEach { item ->
            Card(Modifier.fillMaxWidth().padding(bottom = 10.dp), colors = CardDefaults.cardColors(containerColor = Color.White)) {
                Column(Modifier.padding(16.dp)) {
                    Text(stringResource(item.first), fontWeight = FontWeight.Bold, color = Ink)
                    Text(stringResource(item.second), color = Color.Gray, fontSize = 12.sp)
                }
            }
        }
        Spacer(Modifier.height(6.dp))
        Text(stringResource(R.string.version_footer, APP_VERSION), color = Sea, fontSize = 12.sp)
    }
}

@Composable
private fun SettingsPage(
    selectedLanguage: String,
    networkMode: NetworkMode,
    onNetworkModeChanged: (NetworkMode) -> Unit,
    onSelect: (String) -> Unit
) {
    Column(Modifier.fillMaxSize().padding(20.dp).verticalScroll(rememberScrollState())) {
        Text(stringResource(R.string.settings_title), fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.settings_language_title), fontSize = 18.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.settings_language_note), color = Color.Gray, fontSize = 13.sp)
        Spacer(Modifier.height(14.dp))
        Text(stringResource(R.string.network_mode_title), fontSize = 18.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.network_mode_note), color = Color.Gray, fontSize = 12.sp)
        Spacer(Modifier.height(8.dp))
        NetworkMode.values().forEach { mode ->
            val (titleRes, descriptionRes) = when (mode) {
                NetworkMode.AUTO -> R.string.network_mode_auto to R.string.network_mode_auto_desc
                NetworkMode.GLOBAL -> R.string.network_mode_global to R.string.network_mode_global_desc
                NetworkMode.CHINA -> R.string.network_mode_china to R.string.network_mode_china_desc
                NetworkMode.OFFLINE -> R.string.network_mode_offline to R.string.network_mode_offline_desc
            }
            Card(
                Modifier.fillMaxWidth().padding(bottom = 7.dp).clickable { onNetworkModeChanged(mode) },
                colors = CardDefaults.cardColors(
                    containerColor = if (networkMode == mode) Color(0xFFE1ECE8) else Color.White
                )
            ) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 11.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    RadioButton(
                        selected = networkMode == mode,
                        onClick = { onNetworkModeChanged(mode) },
                        colors = RadioButtonDefaults.colors(selectedColor = Sea)
                    )
                    Column(Modifier.weight(1f).padding(start = 7.dp)) {
                        Text(stringResource(titleRes), color = Ink, fontWeight = FontWeight.SemiBold)
                        Text(stringResource(descriptionRes), color = Color.Gray, fontSize = 11.sp)
                    }
                }
            }
        }
        Spacer(Modifier.height(14.dp))
        languages.forEach { language ->
            val active = selectedLanguage == language.tag
            Card(Modifier.fillMaxWidth().padding(bottom = 8.dp).clickable { onSelect(language.tag) },
                colors = CardDefaults.cardColors(containerColor = if (active) Color(0xFFE1ECE8) else Color.White)) {
                Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 15.dp), verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text(language.name, color = Ink, fontWeight = FontWeight.SemiBold)
                        Text(language.tag, color = Color.Gray, fontSize = 11.sp)
                    }
                    Text(if (active) stringResource(R.string.language_selected) else stringResource(R.string.language_select), color = Sea, fontSize = 12.sp)
                }
            }
        }
        Spacer(Modifier.height(10.dp))
        Text(stringResource(R.string.settings_version, APP_VERSION), color = Color.Gray, fontSize = 12.sp)
    }
}
