package cn.timeatlas.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.compose.ui.platform.LocalContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.delay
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

private val Ink = Color(0xFF182A35)
private val Sea = Color(0xFF1F6670)
private val Paper = Color(0xFFF4F2EC)
private val Gold = Color(0xFFC19A58)
private const val APP_VERSION = "0.2.0"

data class PlaceResult(val name: String, val latitude: Double, val longitude: Double, val category: String)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        MapLibre.getInstance(applicationContext)
        setContent { TimeAtlasApp() }
    }
}

@Composable
private fun TimeAtlasApp() {
    var page by remember { mutableStateOf("地图") }
    var selectedLayer by remember { mutableStateOf("现代地图") }
    var query by remember { mutableStateOf("") }
    var searching by remember { mutableStateOf(false) }
    var results by remember { mutableStateOf(emptyList<PlaceResult>()) }
    var searchMessage by remember { mutableStateOf("") }
    var map by remember { mutableStateOf<MapLibreMap?>(null) }
    var selectedPlace by remember { mutableStateOf<PlaceResult?>(null) }
    var lastSearchAt by remember { mutableLongStateOf(0L) }
    val scope = rememberCoroutineScope()

    fun focus(place: PlaceResult) {
        selectedPlace = place
        map?.animateCamera(
            CameraUpdateFactory.newLatLngZoom(LatLng(place.latitude, place.longitude), 6.0),
            900
        )
        results = emptyList()
        searchMessage = "已定位：${place.name}"
    }

    MaterialTheme(
        colorScheme = lightColorScheme(
            primary = Sea, secondary = Gold, background = Paper,
            surface = Color.White, onPrimary = Color.White, onSurface = Ink
        )
    ) {
        Scaffold(
            containerColor = Paper,
            bottomBar = {
                NavigationBar(containerColor = Color.White) {
                    listOf("地图", "图层", "时间轴", "百科").forEach { item ->
                        NavigationBarItem(
                            selected = page == item,
                            onClick = { page = item },
                            icon = { Text(when(item) { "地图" -> "◎"; "图层" -> "▤"; "时间轴" -> "◷"; else -> "⌕" }, fontSize = 20.sp) },
                            label = { Text(item) }
                        )
                    }
                }
            }
        ) { padding ->
            Column(Modifier.fillMaxSize().padding(padding)) {
                Header()
                when (page) {
                    "地图" -> {
                        Row(
                            Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            OutlinedTextField(
                                value = query,
                                onValueChange = { query = it },
                                modifier = Modifier.weight(1f),
                                placeholder = { Text("搜索国家、城市、河流或山脉") },
                                singleLine = true,
                                shape = RoundedCornerShape(14.dp)
                            )
                            Spacer(Modifier.width(8.dp))
                            Button(
                                enabled = query.isNotBlank() && !searching,
                                onClick = {
                                    scope.launch {
                                        searching = true
                                        searchMessage = ""
                                        results = emptyList()
                                        try {
                                            results = searchPlaces(query.trim())
                                            if (results.isEmpty()) searchMessage = "没有找到结果，请换个关键词。"
                                        } catch (_: Exception) {
                                            searchMessage = "搜索暂时不可用，请检查网络后重试。"
                                        } finally {
                                            searching = false
                                        }
                                    }
                                },
                                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 15.dp)
                            ) { Text(if (searching) "…" else "搜索") }
                        }
                        Box(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 8.dp)) {
                            MapPanel(onMapReady = { readyMap ->
                                map = readyMap
                                selectedPlace?.let { place ->
                                    readyMap.animateCamera(CameraUpdateFactory.newLatLngZoom(LatLng(place.latitude, place.longitude), 6.0))
                                }
                            })
                            Column(Modifier.align(Alignment.TopEnd).padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                FloatingActionButton(
                                    onClick = { page = "图层" },
                                    containerColor = Color.White, contentColor = Sea
                                ) { Text("图层") }
                                FloatingActionButton(
                                    onClick = { map?.animateCamera(CameraUpdateFactory.newLatLngZoom(LatLng(20.0, 0.0), 1.5)) },
                                    containerColor = Color.White, contentColor = Sea
                                ) { Text("◎") }
                            }
                            if (results.isNotEmpty()) {
                                Card(
                                    Modifier.align(Alignment.TopCenter).fillMaxWidth().padding(8.dp),
                                    colors = CardDefaults.cardColors(containerColor = Color.White),
                                    elevation = CardDefaults.cardElevation(defaultElevation = 6.dp)
                                ) {
                                    Column(Modifier.padding(10.dp)) {
                                        Text("搜索结果", color = Sea, fontWeight = FontWeight.Bold)
                                        results.forEach { place ->
                                            Column(
                                                Modifier.fillMaxWidth().clickable { focus(place) }.padding(vertical = 9.dp)
                                            ) {
                                                Text(place.name, color = Ink, fontWeight = FontWeight.Medium, fontSize = 13.sp)
                                                Text(place.category, color = Color.Gray, fontSize = 11.sp)
                                            }
                                            HorizontalDivider(color = Color(0xFFECEBE6))
                                        }
                                    }
                                }
                            }
                            Surface(
                                modifier = Modifier.align(Alignment.BottomCenter).fillMaxWidth().padding(10.dp),
                                shape = RoundedCornerShape(16.dp),
                                color = Color.White.copy(alpha = 0.95f),
                                shadowElevation = 4.dp
                            ) {
                                Column(Modifier.padding(13.dp)) {
                                    Text(selectedPlace?.name ?: "世界 · 现代地理", color = Sea, fontWeight = FontWeight.Bold)
                                    Text(
                                        searchMessage.ifBlank { "拖动、缩放地图；搜索地点后可直接定位。地图底图需要网络。" },
                                        color = Ink, fontSize = 12.sp
                                    )
                                    Text("地图数据与样式归其提供方所有，详见项目说明。", color = Color.Gray, fontSize = 10.sp)
                                }
                            }
                        }
                    }
                    "图层" -> LayerPage(selectedLayer) { selectedLayer = it }
                    "时间轴" -> TimelinePage()
                    else -> EncyclopediaPage()
                }
            }
        }
    }
}

private suspend fun searchPlaces(keyword: String): List<PlaceResult> = withContext(Dispatchers.IO) {
    val encoded = URLEncoder.encode(keyword, "UTF-8")
    val connection = (URL("https://nominatim.openstreetmap.org/search?q=$encoded&format=jsonv2&limit=6&accept-language=zh-CN").openConnection() as HttpURLConnection)
    try {
        connection.requestMethod = "GET"
        connection.connectTimeout = 10000
        connection.readTimeout = 12000
        connection.setRequestProperty("User-Agent", "TimeAtlas-Android/$APP_VERSION")
        connection.setRequestProperty("Accept", "application/json")
        val body = connection.inputStream.bufferedReader().use { it.readText() }
        val array = JSONArray(body)
        (0 until array.length()).mapNotNull { index ->
            val item = array.optJSONObject(index) ?: return@mapNotNull null
            val lat = item.optString("lat").toDoubleOrNull() ?: return@mapNotNull null
            val lon = item.optString("lon").toDoubleOrNull() ?: return@mapNotNull null
            PlaceResult(
                name = item.optString("display_name", keyword).split(",").take(3).joinToString(" · "),
                latitude = lat,
                longitude = lon,
                category = "${item.optString("type", "地点")} · ${item.optString("class", "地理要素")}"
            )
        }
    } finally {
        connection.disconnect()
    }
}

@Composable
private fun Header() {
    Row(
        Modifier.fillMaxWidth().background(Ink).padding(horizontal = 18.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text("◉", color = Gold, fontSize = 27.sp)
        Spacer(Modifier.width(10.dp))
        Column {
            Text("时空地图", color = Color.White, fontSize = 21.sp, fontWeight = FontWeight.Bold)
            Text("探索世界的历史与地理", color = Color(0xFFD5DAD8), fontSize = 11.sp)
        }
        Spacer(Modifier.weight(1f))
        Text("V$APP_VERSION", color = Gold, fontSize = 11.sp, letterSpacing = 1.sp)
    }
}

@Composable
private fun MapPanel(onMapReady: (MapLibreMap) -> Unit) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val mapView = remember {
        MapView(context).also { it.onCreate(Bundle()) }
    }
    DisposableEffect(lifecycle, mapView) {
        val observer = LifecycleEventObserver { _, event ->
            when (event) {
                Lifecycle.Event.ON_START -> mapView.onStart()
                Lifecycle.Event.ON_RESUME -> mapView.onResume()
                Lifecycle.Event.ON_PAUSE -> mapView.onPause()
                Lifecycle.Event.ON_STOP -> mapView.onStop()
                Lifecycle.Event.ON_DESTROY -> mapView.onDestroy()
                else -> Unit
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            mapView.onDestroy()
        }
    }
    AndroidView(
        modifier = Modifier.fillMaxSize(),
        factory = { mapView },
        update = {},
    )
    LaunchedEffect(mapView) {
        mapView.getMapAsync { map ->
            map.setStyle(Style.Builder().fromUri("https://demotiles.maplibre.org/style.json")) {
                map.cameraPosition = org.maplibre.android.camera.CameraPosition.Builder()
                    .target(LatLng(20.0, 0.0)).zoom(1.5).build()
                onMapReady(map)
            }
        }
    }
}

@Composable
private fun LayerPage(selected: String, onSelect: (String) -> Unit) {
    val layers = listOf(
        "现代地图" to "全球底图与现代地理信息 · 当前可用",
        "地形" to "山脉、高原、盆地与地势表达 · 数据接入中",
        "河流湖泊" to "世界主要河流、湖泊与流域 · 数据接入中",
        "人口" to "人口规模、密度与迁移趋势 · 数据接入中",
        "民族" to "民族分布及地区人口构成 · 数据接入中",
        "语言" to "语系、语言与使用区域 · 数据接入中",
        "历史疆域" to "王朝、帝国与国家边界变迁 · 数据接入中"
    )
    Column(Modifier.fillMaxSize().padding(16.dp)) {
        Text("地图图层", fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text("专题数据将逐项接入，未开放图层不会伪装成已上线功能。", color = Color.Gray, fontSize = 12.sp)
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(9.dp)) {
            items(layers) { item ->
                Card(
                    onClick = { if (item.first == "现代地图") onSelect(item.first) },
                    colors = CardDefaults.cardColors(containerColor = if (selected == item.first) Color(0xFFE1ECE8) else Color.White)
                ) {
                    Row(Modifier.fillMaxWidth().padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(item.first, fontWeight = FontWeight.Bold, color = Ink)
                            Text(item.second, fontSize = 12.sp, color = Color.Gray)
                        }
                        Text(if (selected == item.first) "已选择" else if (item.first == "现代地图") "可用" else "规划中", color = Sea, fontSize = 11.sp)
                    }
                }
            }
        }
    }
}

@Composable
private fun TimelinePage() {
    var year by remember { mutableFloatStateOf(2026f) }
    Column(Modifier.fillMaxSize().padding(20.dp)) {
        Text("历史时间轴", fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text("沿时间观察疆域与文明的变迁", color = Color.Gray)
        Spacer(Modifier.height(26.dp))
        Text(if (year < 0) "公元前 ${-year.toInt()} 年" else "公元 ${year.toInt()} 年", fontSize = 34.sp, color = Sea, fontWeight = FontWeight.Bold)
        Slider(value = year, onValueChange = { year = it }, valueRange = -3000f..2026f)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("公元前 3000 年", fontSize = 11.sp)
            Text("公元 2026 年", fontSize = 11.sp)
        }
        Spacer(Modifier.height(20.dp))
        Card(colors = CardDefaults.cardColors(containerColor = Color.White)) {
            Column(Modifier.padding(16.dp)) {
                Text("历史疆域数据接入中", fontWeight = FontWeight.Bold, color = Ink)
                Text("当前时间轴为交互预览，年份变化尚未驱动历史边界。正式历史图层上线时，将同时展示政权名称、疆域范围、时间依据与数据来源。", color = Color.Gray, fontSize = 13.sp)
            }
        }
    }
}

@Composable
private fun EncyclopediaPage() {
    Column(Modifier.fillMaxSize().padding(20.dp)) {
        Text("世界地理百科", fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text("从一处地点，认识它所在的世界", color = Color.Gray)
        Spacer(Modifier.height(16.dp))
        listOf(
            "国家与地区" to "面积、人口、首府、行政区划",
            "自然地理" to "山脉、河流、湖泊、海洋与气候",
            "人文地理" to "民族、语言、文化与人口分布",
            "历史沿革" to "政权更替、疆域变化与历史事件",
            "数据来源" to "数据年份、出处、许可与可信度"
        ).forEach { item ->
            Card(Modifier.fillMaxWidth().padding(bottom = 10.dp), colors = CardDefaults.cardColors(containerColor = Color.White)) {
                Column(Modifier.padding(16.dp)) {
                    Text(item.first, fontWeight = FontWeight.Bold, color = Ink)
                    Text(item.second, color = Color.Gray, fontSize = 12.sp)
                }
            }
        }
        Spacer(Modifier.height(6.dp))
        Text("时空地图 v$APP_VERSION · 数据与功能持续更新", color = Sea, fontSize = 12.sp)
    }
}
