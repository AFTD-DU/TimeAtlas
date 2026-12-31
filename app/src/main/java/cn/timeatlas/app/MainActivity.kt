package cn.timeatlas.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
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
import org.maplibre.android.MapLibre
import org.maplibre.android.maps.MapView
import org.maplibre.android.maps.Style

private val Ink = Color(0xFF182A35)
private val Sea = Color(0xFF1F6670)
private val Paper = Color(0xFFF4F2EC)
private val Gold = Color(0xFFC19A58)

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
    var showLayers by remember { mutableStateOf(false) }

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
                            icon = { Text(when(item) { "地图" -> "◎"; "图层" -> "▤"; "时间轴" -> "◷"; else -> "⌕" }) },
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
                        OutlinedTextField(
                            value = query, onValueChange = { query = it },
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                            placeholder = { Text("搜索国家、城市、河流或山脉") },
                            singleLine = true, shape = RoundedCornerShape(14.dp)
                        )
                        Box(Modifier.weight(1f).fillMaxWidth().padding(horizontal = 10.dp)) {
                            MapPanel()
                            Column(Modifier.align(Alignment.TopEnd).padding(10.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                FloatingActionButton(onClick = { showLayers = !showLayers }, containerColor = Color.White, contentColor = Sea) { Text("图层") }
                                FloatingActionButton(onClick = { query = "" }, containerColor = Color.White, contentColor = Sea) { Text("⌖") }
                            }
                            Surface(
                                modifier = Modifier.align(Alignment.BottomCenter).fillMaxWidth().padding(10.dp),
                                shape = RoundedCornerShape(16.dp), color = Color.White.copy(alpha = 0.94f), shadowElevation = 4.dp
                            ) {
                                Column(Modifier.padding(14.dp)) {
                                    Text("世界 · 现代地理", color = Sea, fontWeight = FontWeight.Bold)
                                    Text("缩放、拖动地图，开始探索世界。专题数据正在逐步接入。", color = Ink, fontSize = 12.sp)
                                }
                            }
                        }
                        if (showLayers) LayerChips(selectedLayer) { selectedLayer = it; showLayers = false }
                    }
                    "图层" -> LayerPage(selectedLayer) { selectedLayer = it }
                    "时间轴" -> TimelinePage()
                    else -> EncyclopediaPage()
                }
            }
        }
    }
}

@Composable
private fun Header() {
    Row(Modifier.fillMaxWidth().background(Ink).padding(horizontal = 18.dp, vertical = 14.dp), verticalAlignment = Alignment.CenterVertically) {
        Text("◉", color = Gold, fontSize = 27.sp)
        Spacer(Modifier.width(10.dp))
        Column {
            Text("时空地图", color = Color.White, fontSize = 21.sp, fontWeight = FontWeight.Bold)
            Text("探索世界的历史与地理", color = Color(0xFFD5DAD8), fontSize = 11.sp)
        }
        Spacer(Modifier.weight(1f))
        Text("TIME ATLAS", color = Gold, fontSize = 10.sp, letterSpacing = 1.5.sp)
    }
}

@Composable
private fun MapPanel() {
    AndroidView(
        modifier = Modifier.fillMaxSize(),
        factory = { context ->
            MapView(context).apply {
                onCreate(null)
                getMapAsync { map ->
                    map.setStyle(Style.Builder().fromUri("https://demotiles.maplibre.org/style.json"))
                }
            }
        },
        update = {}
    )
}

@Composable
private fun LayerChips(selected: String, onChoose: (String) -> Unit) {
    val layers = listOf("现代地图", "地形", "河流湖泊", "人口", "民族", "语言", "历史疆域")
    Column(Modifier.fillMaxWidth().background(Color.White).padding(14.dp)) {
        Text("选择地图主题", fontWeight = FontWeight.Bold, color = Ink)
        Spacer(Modifier.height(8.dp))
        layers.chunked(3).forEach { row ->
            Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                row.forEach { layer ->
                    FilterChip(selected = selected == layer, onClick = { onChoose(layer) }, label = { Text(layer) })
                }
            }
        }
    }
}

@Composable
private fun LayerPage(selected: String, onSelect: (String) -> Unit) {
    val layers = listOf(
        "现代地图" to "全球底图与现代地理信息",
        "地形" to "山脉、高原、盆地与地势表达",
        "河流湖泊" to "世界主要河流、湖泊与流域",
        "人口" to "人口规模、密度与迁移趋势",
        "民族" to "民族分布及地区人口构成",
        "语言" to "语系、语言与使用区域",
        "历史疆域" to "王朝、帝国与国家边界变迁"
    )
    Column(Modifier.fillMaxSize().padding(16.dp)) {
        Text("地图图层", fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text("选择你想观察的地理主题", color = Color.Gray)
        Spacer(Modifier.height(12.dp))
        LazyColumn(verticalArrangement = Arrangement.spacedBy(9.dp)) {
            items(layers) { item ->
                Card(onClick = { onSelect(item.first) }, colors = CardDefaults.cardColors(containerColor = if (selected == item.first) Color(0xFFE1ECE8) else Color.White)) {
                    Row(Modifier.fillMaxWidth().padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(item.first, fontWeight = FontWeight.Bold, color = Ink)
                            Text(item.second, fontSize = 12.sp, color = Color.Gray)
                        }
                        Text(if (selected == item.first) "已选择" else "›", color = Sea)
                    }
                }
            }
        }
        Text("说明：除现代底图外，其余专题目前为功能规划入口，数据接入后开放。", color = Color.Gray, fontSize = 12.sp, modifier = Modifier.padding(top = 12.dp))
    }
}

@Composable
private fun TimelinePage() {
    var year by remember { mutableFloatStateOf(2026f) }
    Column(Modifier.fillMaxSize().padding(20.dp)) {
        Text("历史时间轴", fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Ink)
        Text("沿时间观察疆域与文明的变迁", color = Color.Gray)
        Spacer(Modifier.height(26.dp))
        Text("${year.toInt()} 年", fontSize = 36.sp, color = Sea, fontWeight = FontWeight.Bold)
        Slider(value = year, onValueChange = { year = it }, valueRange = -3000f..2026f)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("公元前 3000 年", fontSize = 11.sp)
            Text("公元 2026 年", fontSize = 11.sp)
        }
        Spacer(Modifier.height(20.dp))
        Card(colors = CardDefaults.cardColors(containerColor = Color.White)) {
            Column(Modifier.padding(16.dp)) {
                Text("历史地图正在建设", fontWeight = FontWeight.Bold, color = Ink)
                Text("时间轴交互已搭建。历史疆域数据尚未接入，当前年份滑动仅用于预览控件。后续将按时代、政权和数据来源逐步完善。", color = Color.Gray, fontSize = 13.sp)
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
    }
}
