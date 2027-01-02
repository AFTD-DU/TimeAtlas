package cn.timeatlas.app

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.Locale

private val DATA_CATALOG_URL = NetworkEndpoints.DATA_CATALOG

private data class CatalogEntry(
    val id: String, val name: String, val topic: String, val status: String,
    val coverage: String, val resolution: String, val value: String, val license: String,
    val licenseStatus: String, val accessMode: String, val url: String, val caveat: String,
    val sizeBytes: Long?, val sha256: String?, val checksumStatus: String
)

private data class CatalogSnapshot(
    val schemaVersion: Int, val updatedAt: String, val entries: List<CatalogEntry>
)

private fun parseCatalogSnapshot(raw: String): CatalogSnapshot {
    val root = JSONObject(raw)
    val rows = root.getJSONArray("datasets")
    val entries = (0 until rows.length()).map { index ->
        val item = rows.getJSONObject(index)
        CatalogEntry(
            id = item.getString("id"), name = item.getString("name"),
            topic = item.optString("topic", "other"), status = item.optString("status", "candidate"),
            coverage = item.optString("coverage", "—"), resolution = item.optString("resolution", "—"),
            value = item.optString("value", "—"), license = item.optString("license", "—"),
            licenseStatus = item.optString("license_status", "unresolved"),
            accessMode = item.optString("access_mode", "official_catalog"),
            url = item.optString("url", ""), caveat = item.optString("caveat", ""),
            sizeBytes = if (item.isNull("estimated_size_bytes")) null else item.optLong("estimated_size_bytes"),
            sha256 = if (item.isNull("sha256")) null else item.optString("sha256").takeIf { it.isNotBlank() },
            checksumStatus = item.optString("checksum_status", "not_measured")
        )
    }
    return CatalogSnapshot(root.optInt("schema_version", 1), root.optString("updated_at", "—"), entries)
}

private suspend fun readCatalogCache(context: android.content.Context): CatalogSnapshot? =
    withContext(Dispatchers.IO) {
        val file = File(context.cacheDir, "timeatlas-data-catalog.json")
        if (!file.isFile) return@withContext null
        runCatching { parseCatalogSnapshot(file.readText(Charsets.UTF_8)) }.getOrNull()
    }

private suspend fun downloadCatalog(context: android.content.Context): CatalogSnapshot =
    withContext(Dispatchers.IO) {
        val connection = URL(DATA_CATALOG_URL).openConnection() as HttpURLConnection
        try {
            connection.requestMethod = "GET"
            connection.connectTimeout = 12000
            connection.readTimeout = 20000
            connection.setRequestProperty("User-Agent", "TimeAtlas-Android/0.9.4")
            connection.setRequestProperty("Accept", "application/json")
            val code = connection.responseCode
            if (code !in 200..299) error("HTTP $code")
            val raw = connection.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
            val snapshot = parseCatalogSnapshot(raw)
            File(context.cacheDir, "timeatlas-data-catalog.json").writeText(raw, Charsets.UTF_8)
            snapshot
        } finally {
            connection.disconnect()
        }
    }

@Composable
internal fun DataCatalogScreen(networkMode: NetworkMode = NetworkMode.AUTO) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var entries by remember { mutableStateOf<List<CatalogEntry>>(emptyList()) }
    var updatedAt by remember { mutableStateOf("—") }
    var schemaVersion by remember { mutableStateOf("—") }
    var loading by remember { mutableStateOf(false) }
    var loaded by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf("") }

    fun refresh() {
        scope.launch {
            loading = true
            error = ""
            try {
                if (!networkMode.allowsRemoteDataRefresh) {
                    val cached = readCatalogCache(context)
                    if (cached != null) {
                        entries = cached.entries
                        updatedAt = cached.updatedAt
                        schemaVersion = cached.schemaVersion.toString()
                        loaded = true
                    } else {
                        error = context.getString(R.string.catalog_load_failed)
                    }
                } else {
                    val snapshot = runCatching { downloadCatalog(context) }.getOrElse { exception ->
                        val cached = readCatalogCache(context)
                        if (cached != null) {
                            entries = cached.entries
                            updatedAt = cached.updatedAt
                            schemaVersion = cached.schemaVersion.toString()
                            loaded = true
                            error = context.getString(R.string.catalog_load_error, exception.message ?: "")
                            return@launch
                        }
                        throw exception
                    }
                    entries = snapshot.entries
                    updatedAt = snapshot.updatedAt
                    schemaVersion = snapshot.schemaVersion.toString()
                    loaded = true
                }
            } catch (exception: Exception) {
                error = exception.message ?: context.getString(R.string.catalog_load_failed)
            } finally {
                loading = false
            }
        }
    }

    LaunchedEffect(Unit) {
        val cached = readCatalogCache(context)
        if (cached != null) {
            entries = cached.entries
            updatedAt = cached.updatedAt
            schemaVersion = cached.schemaVersion.toString()
            loaded = true
        }
        if (networkMode.allowsRemoteDataRefresh) refresh()
    }

    Column(
        Modifier.fillMaxSize().padding(horizontal = 14.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Row(
            Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.catalog_title), fontSize = 22.sp, fontWeight = FontWeight.Bold, color = Color(0xFF182A35))
                Text(stringResource(R.string.catalog_subtitle), fontSize = 12.sp, color = Color.Gray)
            }
            OutlinedButton(onClick = { refresh() }, enabled = !loading) {
                Text(stringResource(R.string.catalog_refresh), fontSize = 12.sp)
            }
        }

        Card(colors = CardDefaults.cardColors(containerColor = Color.White), shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(if (loaded) entries.size.toString() else "—", fontSize = 28.sp, fontWeight = FontWeight.Bold, color = Color(0xFF1F6670))
                    Spacer(Modifier.width(7.dp))
                    Text(stringResource(R.string.catalog_dataset_count), fontSize = 12.sp, color = Color.Gray)
                }
                Text(stringResource(R.string.catalog_version, schemaVersion, updatedAt), fontSize = 11.sp, color = Color.Gray)
                Text(stringResource(R.string.catalog_notice), fontSize = 11.sp, color = Color(0xFF68777A))
            }
        }

        if (loading && entries.isEmpty()) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center) { CircularProgressIndicator() }
        }
        if (error.isNotBlank()) {
            Surface(color = Color(0xFFFFF3E0), shape = RoundedCornerShape(12.dp)) {
                Text(stringResource(R.string.catalog_load_error, error), Modifier.fillMaxWidth().padding(12.dp), color = Color(0xFF80521A), fontSize = 12.sp)
            }
        }

        if (entries.isEmpty() && !loading) {
            Text(stringResource(R.string.catalog_empty), color = Color.Gray, fontSize = 13.sp)
        } else {
            LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(9.dp)) {
                items(entries, key = { it.id }) { entry -> CatalogEntryCard(entry) }
            }
        }
    }
}

@Composable
private fun CatalogEntryCard(entry: CatalogEntry) {
    val context = LocalContext.current
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        shape = RoundedCornerShape(16.dp),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
    ) {
        Column(Modifier.padding(13.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(entry.name, Modifier.weight(1f), fontWeight = FontWeight.SemiBold, color = Color(0xFF182A35), fontSize = 15.sp)
                Surface(color = Color(0xFFEAF2EF), shape = RoundedCornerShape(20.dp)) {
                    Text(
                        when (entry.status) {
                            "integrated" -> stringResource(R.string.catalog_status_integrated)
                            "verified_not_integrated" -> stringResource(R.string.catalog_status_verified)
                            else -> stringResource(R.string.catalog_status_candidate)
                        },
                        Modifier.padding(horizontal = 8.dp, vertical = 4.dp), fontSize = 10.sp, color = Color(0xFF1F6670)
                    )
                }
            }
            Text("${entry.topic} · ${entry.id}", fontSize = 10.sp, color = Color.Gray)
            Text(stringResource(R.string.catalog_coverage, entry.coverage), fontSize = 11.sp, color = Color(0xFF33454C))
            Text(stringResource(R.string.catalog_resolution, entry.resolution), fontSize = 11.sp, color = Color(0xFF33454C))
            Text(stringResource(R.string.catalog_value, entry.value), fontSize = 11.sp, color = Color(0xFF33454C))
            val licenseLabel = when (entry.licenseStatus) {
                "verified_open" -> stringResource(R.string.catalog_license_open)
                "verified_restricted" -> stringResource(R.string.catalog_license_restricted)
                else -> stringResource(R.string.catalog_license_unresolved)
            }
            Text(stringResource(R.string.catalog_license_status, licenseLabel), fontSize = 11.sp, color = if (entry.licenseStatus == "unresolved") Color(0xFF9A5B19) else Color(0xFF52676B))
            Text(stringResource(R.string.catalog_license_text, entry.license), fontSize = 10.sp, color = Color(0xFF68777A), maxLines = 4, overflow = TextOverflow.Ellipsis)
            Text(stringResource(R.string.catalog_access_mode, entry.accessMode), fontSize = 10.sp, color = Color.Gray)
            Text(stringResource(R.string.catalog_size, entry.sizeBytes?.let { formatCatalogSize(it) } ?: stringResource(R.string.catalog_not_measured)), fontSize = 11.sp, color = Color.Gray)
            Text(stringResource(R.string.catalog_checksum, entry.sha256 ?: stringResource(R.string.catalog_not_available)), fontSize = 10.sp, color = Color.Gray)
            Text(stringResource(R.string.catalog_checksum_state, entry.checksumStatus), fontSize = 10.sp, color = Color.Gray)
            if (entry.caveat.isNotBlank()) Text(entry.caveat, fontSize = 10.sp, color = Color(0xFF68777A), lineHeight = 14.sp)
            if (entry.url.startsWith("https://")) {
                OutlinedButton(
                    onClick = { runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(entry.url))) } },
                    modifier = Modifier.align(Alignment.End)
                ) { Text(stringResource(R.string.catalog_open_source), fontSize = 11.sp) }
            }
        }
    }
}

private fun formatCatalogSize(bytes: Long): String {
    val units = listOf("B", "KB", "MB", "GB", "TB")
    var value = bytes.toDouble()
    var unit = 0
    while (value >= 1024.0 && unit < units.lastIndex) { value /= 1024.0; unit++ }
    return String.format(Locale.ROOT, "%.1f %s", value, units[unit])
}
