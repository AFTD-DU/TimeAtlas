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
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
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
private const val APP_VERSION = "0.5.0"

data class PlaceResult(val name: String, val latitude: Double, val longitude: Double, val categoryRes: Int)
data class AppLanguage(val tag: String, val name: String)
private val languages = listOf(
    AppLanguage("zh-CN", "简体中文"), AppLanguage("en", "English"),
    AppLanguage("de", "Deutsch"), AppLanguage("fr", "Français"),
    AppLanguage("es", "Español"), AppLanguage("ja", "日本語"),
    AppLanguage("ko", "한국어")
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
    val scope = rememberCoroutineScope()
    val context = LocalContext.current
    val currentTag = AppCompatDelegate.getApplicationLocales().toLanguageTags()
        .ifBlank { Locale.getDefault().toLanguageTag() }
    val selectedLanguage = languages.firstOrNull {
        currentTag.equals(it.tag, true) || currentTag.startsWith(it.tag.substringBefore('-'), true)
    }?.tag ?: "zh-CN"

    fun locate(place: PlaceResult) {
        selected = place
        map?.animateCamera(CameraUpdateFactory.newLatLngZoom(LatLng(place.latitude, place.longitude), 6.0), 900)
        results = emptyList()
        message = context.getString(R.string.located, place.name)
    }

    MaterialTheme(colorScheme = lightColorScheme(primary = Sea, secondary = Gold, background = Paper, surface = Color.White, onPrimary = Color.White, onSurface = Ink)) {
        Scaffold(
            containerColor = Paper,
            bottomBar = {
                NavigationBar(containerColor = Color.White) {
                    listOf(
                        Triple("map", R.string.nav_map, "◎"),
                        Triple("layers", R.string.nav_layers, "▤"),
                        Triple("timeline", R.string.nav_timeline, "◷"),
                        Triple("encyclopedia", R.string.nav_encyclopedia, "⌕"),
                        Triple("settings", R.string.nav_settings, "⚙")
                    ).forEach { tab ->
                        NavigationBarItem(selected = page == tab.first, onClick = { page = tab.first },
                            icon = { Text(tab.third, fontSize = 19.sp) },
                            label = { Text(stringResource(tab.second), fontSize = 10.sp, maxLines = 1) })
                    }
                }
            }
        ) { padding ->
            Column(Modifier.fillMaxSize().padding(padding)) {
                Header()
                when (page) {
                    "map" -> {
                        Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                            OutlinedTextField(value = query, onValueChange = { query = it }, modifier = Modifier.weight(1f),
                                placeholder = { Text(stringResource(R.string.search_hint)) }, singleLine = true, shape = RoundedCornerShape(14.dp))
                            Spacer(Modifier.width(8.dp))
                            Button(enabled = query.isNotBlank() && !searching, onClick = {
                                scope.launch {
                                    searching = true
                                    message = ""
                                    results = emptyList()
                                    try {
                                        val wait = (1100L - (System.currentTimeMillis() - lastSearch)).coerceAtLeast(0L)
                                        if (wait > 0) delay(wait)
                                        lastSearch = System.currentTimeMillis()
                                        results = searchPlaces(query.trim(), selectedLanguage)
                                        if (results.isEmpty()) message = context.getString(R.string.no_results)
                                    } catch (_: Exception) {
                                        message = context.getString(R.string.search_failed)
                                    } finally { searching = false }
                                }
                            }, contentPadding = PaddingValues(horizontal = 14.dp, vertical = 15.dp)) {
                                Text(if (searching) stringResource(R.string.searching) else stringResource(R.string.search))
                            }
                        }
                        Box(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 8.dp)) {
                            MapPanel(languageTag = selectedLanguage, terrainEnabled = terrainEnabled, waterEnabled = waterEnabled) { ready ->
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
                                }
                            }
                        }
                    }
                    "layers" -> LayerPage(
                        terrainEnabled = terrainEnabled,
                        waterEnabled = waterEnabled,
                        onTerrainChanged = { terrainEnabled = it },
                        onWaterChanged = { waterEnabled = it }
                    )
                    "timeline" -> TimelinePage()
                    "encyclopedia" -> EncyclopediaPage()
                    else -> SettingsPage(selectedLanguage) { tag ->
                        AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags(tag))
                    }
                }
            }
        }
    }
}

private suspend fun searchPlaces(keyword: String, languageTag: String): List<PlaceResult> = withContext(Dispatchers.IO) {
    val q = URLEncoder.encode(keyword, "UTF-8")
    val lang = URLEncoder.encode(languageTag, "UTF-8")
    val connection = URL("https://nominatim.openstreetmap.org/search?q=$q&format=jsonv2&limit=6&accept-language=$lang").openConnection() as HttpURLConnection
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
            val category = when (item.optString("type")) {
                "country" -> R.string.category_country
                "state", "county", "administrative" -> R.string.category_region
                "city" -> R.string.category_city
                "town", "village", "hamlet", "suburb" -> R.string.category_settlement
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
    Row(Modifier.fillMaxWidth().background(Ink).padding(horizontal = 18.dp, vertical = 11.dp), verticalAlignment = Alignment.CenterVertically) {
        Text("◉", color = Gold, fontSize = 27.sp)
        Spacer(Modifier.width(10.dp))
        Column {
            Text(stringResource(R.string.app_name), color = Color.White, fontSize = 21.sp, fontWeight = FontWeight.Bold)
            Text(stringResource(R.string.tagline), color = Color(0xFFD5DAD8), fontSize = 11.sp)
        }
        Spacer(Modifier.weight(1f))
        Text("V$APP_VERSION", color = Gold, fontSize = 11.sp, letterSpacing = 1.sp)
    }
}

@Composable
private fun MapPanel(
    languageTag: String,
    terrainEnabled: Boolean,
    waterEnabled: Boolean,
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
    AndroidView(factory = { mapView }, modifier = Modifier.fillMaxSize().clip(RoundedCornerShape(18.dp)))

    LaunchedEffect(mapView) {
        mapView.getMapAsync { map ->
            mapLibreMap = map
            map.setStyle(Style.Builder().fromUri("https://tiles.openfreemap.org/styles/liberty")) { style ->
                applyLocalizedMapLabels(style, languageTag)
                applyMapLayerVisibility(style, terrainEnabled, waterEnabled)
                map.cameraPosition = org.maplibre.android.camera.CameraPosition.Builder()
                    .target(LatLng(20.0, 0.0)).zoom(1.5).build()
                styleReady = true
                latestOnMapReady(map)
            }
        }
    }
    LaunchedEffect(mapLibreMap, styleReady, languageTag, terrainEnabled, waterEnabled) {
        if (!styleReady) return@LaunchedEffect
        val style = mapLibreMap?.style ?: return@LaunchedEffect
        applyLocalizedMapLabels(style, languageTag)
        applyMapLayerVisibility(style, terrainEnabled, waterEnabled)
    }
}

@Composable
private fun LayerPage(
    terrainEnabled: Boolean,
    waterEnabled: Boolean,
    onTerrainChanged: (Boolean) -> Unit,
    onWaterChanged: (Boolean) -> Unit
) {
    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 14.dp).verticalScroll(rememberScrollState())) {
        Text(stringResource(R.string.layers_title), fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.layers_note), color = Color.Gray, fontSize = 12.sp)
        Spacer(Modifier.height(14.dp))
        Card(colors = CardDefaults.cardColors(containerColor = Color.White)) {
            Column(Modifier.fillMaxWidth().padding(16.dp)) {
                Text(stringResource(R.string.layer_modern), fontWeight = FontWeight.Bold, color = Ink)
                Text(stringResource(R.string.layer_modern_desc), fontSize = 12.sp, color = Color.Gray)
            }
        }
        Spacer(Modifier.height(10.dp))
        LayerSwitchCard(
            title = stringResource(R.string.layer_terrain),
            description = stringResource(R.string.layer_terrain_desc),
            checked = terrainEnabled,
            onCheckedChange = onTerrainChanged
        )
        Spacer(Modifier.height(10.dp))
        LayerSwitchCard(
            title = stringResource(R.string.layer_water),
            description = stringResource(R.string.layer_water_desc),
            checked = waterEnabled,
            onCheckedChange = onWaterChanged
        )
        Spacer(Modifier.height(10.dp))
        val informationalLayers = listOf(
            R.string.layer_population to R.string.layer_population_desc,
            R.string.layer_ethnic to R.string.layer_ethnic_desc,
            R.string.layer_language to R.string.layer_language_desc,
            R.string.layer_history to R.string.layer_history_desc
        )
        informationalLayers.forEach { item ->
            Card(
                Modifier.fillMaxWidth().padding(bottom = 9.dp),
                colors = CardDefaults.cardColors(containerColor = Color.White)
            ) {
                Column(Modifier.fillMaxWidth().padding(15.dp)) {
                    Text(stringResource(item.first), fontWeight = FontWeight.Bold, color = Ink)
                    Text(stringResource(item.second), fontSize = 12.sp, color = Color.Gray)
                }
            }
        }
    }
}

@Composable
private fun LayerSwitchCard(
    title: String,
    description: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Card(colors = CardDefaults.cardColors(containerColor = if (checked) Color(0xFFE7F0EC) else Color.White)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 15.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text(title, fontWeight = FontWeight.Bold, color = Ink)
                Text(description, fontSize = 12.sp, color = Color.Gray)
            }
            Switch(checked = checked, onCheckedChange = onCheckedChange)
        }
    }
}

@Composable
private fun TimelinePage() {
    var year by remember { mutableFloatStateOf(2026f) }
    Column(Modifier.fillMaxSize().padding(20.dp)) {
        Text(stringResource(R.string.timeline_title), fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.timeline_subtitle), color = Color.Gray)
        Spacer(Modifier.height(26.dp))
        Text(if (year < 0) stringResource(R.string.year_bce, -year.toInt()) else stringResource(R.string.year_ce, year.toInt()),
            fontSize = 34.sp, color = Sea, fontWeight = FontWeight.Bold)
        Slider(value = year, onValueChange = { year = it }, valueRange = -3000f..2026f)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(stringResource(R.string.year_min), fontSize = 11.sp)
            Text(stringResource(R.string.year_max), fontSize = 11.sp)
        }
        Spacer(Modifier.height(20.dp))
        Card(colors = CardDefaults.cardColors(containerColor = Color.White)) {
            Column(Modifier.padding(16.dp)) {
                Text(stringResource(R.string.history_pending_title), fontWeight = FontWeight.Bold, color = Ink)
                Text(stringResource(R.string.history_pending_desc), color = Color.Gray, fontSize = 13.sp)
            }
        }
    }
}

@Composable
private fun EncyclopediaPage() {
    var showAdminExplorer by remember { mutableStateOf(false) }
    if (showAdminExplorer) {
        GlobalAdminExplorer(languageTag = selectedLanguage, onClose = { showAdminExplorer = false })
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
private fun SettingsPage(selectedLanguage: String, onSelect: (String) -> Unit) {
    Column(Modifier.fillMaxSize().padding(20.dp)) {
        Text(stringResource(R.string.settings_title), fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.settings_language_note), color = Color.Gray, fontSize = 13.sp)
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
}@Composable
private fun MapPanel(
    languageTag: String,
    terrainEnabled: Boolean,
    waterEnabled: Boolean,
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
    AndroidView(factory = { mapView }, modifier = Modifier.fillMaxSize().clip(RoundedCornerShape(18.dp)))

    LaunchedEffect(mapView) {
        mapView.getMapAsync { map ->
            mapLibreMap = map
            map.setStyle(Style.Builder().fromUri("https://tiles.openfreemap.org/styles/liberty")) { style ->
                applyLocalizedMapLabels(style, languageTag)
                applyMapLayerVisibility(style, terrainEnabled, waterEnabled)
                map.cameraPosition = org.maplibre.android.camera.CameraPosition.Builder()
                    .target(LatLng(20.0, 0.0)).zoom(1.5).build()
                styleReady = true
                latestOnMapReady(map)
            }
        }
    }
    LaunchedEffect(mapLibreMap, styleReady, languageTag, terrainEnabled, waterEnabled) {
        if (!styleReady) return@LaunchedEffect
        val style = mapLibreMap?.style ?: return@LaunchedEffect
        applyLocalizedMapLabels(style, languageTag)
        applyMapLayerVisibility(style, terrainEnabled, waterEnabled)
    }
}

@Composable
private fun LayerPage(
    terrainEnabled: Boolean,
    waterEnabled: Boolean,
    onTerrainChanged: (Boolean) -> Unit,
    onWaterChanged: (Boolean) -> Unit
) {
    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 14.dp)) {
        Text(stringResource(R.string.layers_title), fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text(stringResource(R.string.layers_note), color = Color.Gray, fontSize = 12.sp)
        Spacer(Modifier.height(14.dp))
        Card(colors = CardDefaults.cardColors(containerColor = Color.White)) {
            Column(Modifier.fillMaxWidth().padding(16.dp)) {
                Text(stringResource(R.string.layer_modern), fontWeight = FontWeight.Bold, color = Ink)
                Text(stringResource(R.string.layer_modern_desc), fontSize = 12.sp, color = Color.Gray)
            }
        }
        Spacer(Modifier.height(10.dp))
        LayerSwitchCard(
            title = stringResource(R.string.layer_terrain),
            description = stringResource(R.string.layer_terrain_desc),
            checked = terrainEnabled,
            onCheckedChange = onTerrainChanged
        )
        Spacer(Modifier.height(10.dp))
        LayerSwitchCard(
            title = stringResource(R.string.layer_water),
            description = stringResource(R.string.layer_water_desc),
            checked = waterEnabled,
            onCheckedChange = onWaterChanged
        )
        Spacer(Modifier.height(10.dp))
        val informationalLayers = listOf(
            R.string.layer_population to R.string.layer_population_desc,
            R.string.layer_ethnic to R.string.layer_ethnic_desc,
            R.string.layer_language to R.string.layer_language_desc,
            R.string.layer_history to R.string.layer_history_desc
        )
        LazyColumn(verticalArrangement = Arrangement.spacedBy(9.dp)) {
            items(informationalLayers) { item ->
                Card(colors = CardDefaults.cardColors(containerColor = Color.White)) {
                    Column(Modifier.fillMaxWidth().padding(15.dp)) {
                        Text(stringResource(item.first), fontWeight = FontWeight.Bold, color = Ink)
                        Text(stringResource(item.second), fontSize = 12.sp, color = Color.Gray)
                    }
                }
            }
        }
    }
}

@Composable
private fun LayerSwitchCard(
    title: String,
    description: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Card(colors = CardDefaults.cardColors(containerColor = if (checked) Color(0xFFE7F0EC) else Color.White)) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 15.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text(title, fontWeight = FontWeight.Bold, color = Ink)
                Text(description, fontSize = 12.sp, color = Color.Gray)
            }
            Switch(checked = checked, onCheckedChange = onCheckedChange)
        }
    }
}

