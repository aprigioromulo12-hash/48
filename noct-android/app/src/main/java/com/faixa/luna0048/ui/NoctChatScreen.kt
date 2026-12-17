package com.faixa.luna0048.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NoctChatScreen(viewModel: NoctViewModel) {
    val state by viewModel.uiState.collectAsState()
    var promptText by remember { mutableStateOf("") }

    Scaffold(
        topBar = {
            TopAppBar(title = { Text("48", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold) })
        }
    ) { padding ->
        Column(modifier = Modifier.fillMaxSize().padding(padding).padding(horizontal = 16.dp, vertical = 12.dp)) {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Provider.values().forEach { p ->
                    FilterChip(selected = state.provider == p, onClick = { viewModel.setProvider(p) }, label = { Text(p.label) })
                }
            }
            Spacer(modifier = Modifier.height(8.dp))
            OutlinedTextField(value = state.serverUrl, onValueChange = viewModel::updateServerUrl, label = { Text("Servidor (http://IP:8000)") }, singleLine = true, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = state.token, onValueChange = viewModel::updateToken, label = { Text("Token (opcional)") }, singleLine = true, modifier = Modifier.fillMaxWidth().padding(top = 6.dp))
            Row(modifier = Modifier.fillMaxWidth().padding(top = 6.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Web", style = MaterialTheme.typography.labelMedium)
                    Switch(checked = state.allowWeb, onCheckedChange = viewModel::toggleAllowWeb)
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("RAG Local", style = MaterialTheme.typography.labelMedium)
                    Switch(checked = state.allowLocalRag, onCheckedChange = viewModel::toggleAllowLocalRag)
                }
            }

            if (state.isLoading) LinearProgressIndicator(modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp))

            state.errorMessage?.let { err ->
                OutlinedCard(modifier = Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
                    Text(err, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall, modifier = Modifier.padding(12.dp))
                }
            }

            LazyColumn(modifier = Modifier.weight(1f).fillMaxWidth().padding(vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                items(state.messages, key = { it.id }) { msg ->
                    OutlinedCard(modifier = Modifier.fillMaxWidth()) {
                        Column(modifier = Modifier.padding(12.dp)) {
                            Text(if (msg.isUser) "Você" else "48", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                            Spacer(modifier = Modifier.height(4.dp))
                            Text(msg.text, style = MaterialTheme.typography.bodyMedium)
                            if (msg.trace.isNotEmpty()) {
                                HorizontalDivider(modifier = Modifier.padding(vertical = 8.dp))
                                Text("O que a IA executou", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.secondary)
                                msg.trace.forEach { t ->
                                    Text("• ${t.toolName} [${t.status}] ${t.summary}", style = MaterialTheme.typography.bodySmall)
                                }
                            }
                            if (msg.sources.isNotEmpty()) {
                                HorizontalDivider(modifier = Modifier.padding(vertical = 8.dp))
                                Text("Links encontrados (não avaliados)", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.secondary)
                                msg.sources.forEach { src ->
                                    Text("• ${src.title} — ${src.url}", style = MaterialTheme.typography.bodySmall)
                                }
                            }
                            if (msg.localDocs.isNotEmpty()) {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text("Documentos locais: ${msg.localDocs.joinToString(", ")}", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.secondary)
                            }
                        }
                    }
                }
            }

            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(value = promptText, onValueChange = { promptText = it }, placeholder = { Text("Pergunte algo...") }, modifier = Modifier.weight(1f), maxLines = 3)
                Button(onClick = { viewModel.sendQuery(promptText); promptText = "" }, enabled = !state.isLoading && promptText.isNotBlank()) { Text("Enviar") }
            }
        }
    }
}
