package cn.timeatlas.app

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

private suspend fun fetchCShapesAtYear(context: android.content.Context, year: Int): String = withContext(Dispatchers.IO) {
    require(year in 1886..2019)
    val cache = File(context.cacheDir, "timeatlas-cshapes-$year.geojson")
    if (cache.isFile && System.currentTimeMillis() - cache.lastModified() < 30L * 24L * 60L * 60L * 1000L) return@withContext cache.readText()
    val url = "https://demo.ldproxy.net/cshapes/collections/boundary/items?datetime=$year-01-01&limit=1000&f=json"
    val connection = URL(url).openConnection() as HttpURLConnection
    try {
        connection.requestMethod = "GET"
        connection.connectTimeout = 15000
        connection.readTimeout = 45000
        connection.setRequestProperty("User-Agent", "TimeAtlas/0.9.2 (Android; https://github.com/AFTD-DU/TimeAtlas)")
        connection.setRequestProperty("Accept", "application/geo+json, application/json")
        val code = connection.responseCode
        if (code !in 200..299) throw IllegalStateException("CShapes HTTP $code")
        val result = connection.inputStream.bufferedReader().use { it.readText() }
        val features = JSONObject(result).optJSONArray("features") ?: throw IllegalStateException("CShapes response has no features array")
        if (features.length() == 0) throw IllegalStateException("No CShapes boundaries returned for $year")
        cache.parentFile?.mkdirs()
        runCatching { cache.writeText(result) }
        result
    } finally { connection.disconnect() }
}

@Composable
internal fun HistoricalTimelinePage() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var year by remember { mutableFloatStateOf(2019f) }
    var geoJson by remember { mutableStateOf<String?>(null) }
    var loading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf("") }
    var selectedCountry by remember { mutableStateOf("") }
    var featureCount by remember { mutableIntStateOf(0) }
    var yearInput by remember { mutableStateOf("2019") }
    var inputBce by remember { mutableStateOf(false) }
    val selectedYear = year.toInt()
    val isBce = selectedYear <= 0
    LaunchedEffect(selectedYear) { yearInput = if (isBce) (1 - selectedYear).toString() else selectedYear.toString(); inputBce = isBce }
    val yearLabel = if (isBce) stringResource(R.string.year_bce, 1 - selectedYear) else stringResource(R.string.year_ce, selectedYear)
    val hasCShapesData = selectedYear in 1886..2019
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(stringResource(R.string.timeline_title), fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Color(0xFF182A35))
        Text(stringResource(R.string.timeline_subtitle), color = Color.Gray, fontSize = 13.sp)
        Text(stringResource(R.string.history_data_range), color = Color.Gray, fontSize = 12.sp)
        Text(yearLabel, fontSize = 34.sp, color = Color(0xFF1F6670), fontWeight = FontWeight.Bold)
        Slider(value = year, onValueChange = { year = it.toInt().toFloat(); selectedCountry = ""; geoJson = null; featureCount = 0; error = "" }, valueRange = -9999f..2023f, steps = 0)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            FilterChip(selected = inputBce, onClick = { inputBce = true }, label = { Text(stringResource(R.string.era_bce)) })
            FilterChip(selected = !inputBce, onClick = { inputBce = false }, label = { Text(stringResource(R.string.era_ce)) })
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(
                value = yearInput,
                onValueChange = { yearInput = it.filter(Char::isDigit).take(5) },
                modifier = Modifier.weight(1f),
                label = { Text(stringResource(R.string.year_input_label)) },
                placeholder = { Text(stringResource(R.string.year_input_hint)) },
                singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number)
            )
            Button(onClick = {
                val entered = yearInput.toIntOrNull()
                val max = if (inputBce) 10000 else 2023
                if (entered == null || entered !in 1..max) {
                    error = context.getString(R.string.year_invalid, max)
                } else {
                    val target = if (inputBce) 1 - entered else entered
                    year = target.toFloat(); selectedCountry = ""; geoJson = null; featureCount = 0; error = ""
                }
            }) { Text(stringResource(R.string.year_go)) }
        }
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            listOf(
                R.string.era_prehistory to -9999,
                R.string.era_ancient to -999,
                R.string.era_medieval to 1000,
                R.string.era_early_modern to 1500,
                R.string.era_modern to 2000
            ).forEach { (label, target) ->
                TextButton(onClick = { year = target.toFloat(); selectedCountry = ""; geoJson = null; featureCount = 0; error = "" }, contentPadding = PaddingValues(horizontal = 4.dp)) {
                    Text(stringResource(label), fontSize = 10.sp, maxLines = 1)
                }
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) { Text(stringResource(R.string.year_min), fontSize = 11.sp); Text(stringResource(R.string.year_max), fontSize = 11.sp) }
        Button(enabled = !loading && hasCShapesData, onClick = {
            scope.launch {
                loading = true; error = ""; selectedCountry = ""
                try {
                    val data = fetchCShapesAtYear(context, selectedYear)
                    geoJson = data
                    featureCount = JSONObject(data).optJSONArray("features")?.length() ?: 0
                } catch (e: Exception) { geoJson = null; featureCount = 0; error = e.message ?: context.getString(R.string.history_no_data) }
                finally { loading = false }
            }
        }, modifier = Modifier.fillMaxWidth()) { Text(if (loading) stringResource(R.string.history_loading) else stringResource(R.string.history_load_button)) }
        if (error.isNotBlank()) Text(stringResource(R.string.history_error, error), color = MaterialTheme.colorScheme.error, fontSize = 12.sp)
        if (featureCount > 0) {
            Text("$featureCount · $yearLabel", color = Color(0xFF1F6670), fontWeight = FontWeight.SemiBold, fontSize = 12.sp)
            if (selectedCountry.isNotBlank()) Text(stringResource(R.string.history_selected, selectedCountry), color = Color(0xFF182A35), fontSize = 12.sp)
            AdminBoundaryMap(geoJson = geoJson!!, modifier = Modifier.fillMaxWidth().height(420.dp), idProperty = "fid", labelProperty = "statename", fitBounds = false, languageTag = "en") { _, name -> selectedCountry = name }
        }
        Text(stringResource(R.string.history_attribution), color = Color.Gray, fontSize = 10.sp)
    }
}
