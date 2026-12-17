package com.faixa.luna0048.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.faixa.luna0048.data.NoctApiClient
import com.faixa.luna0048.data.ToolTraceEntry
import com.faixa.luna0048.data.VerifiedSource
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

enum class Provider(val apiValue: String, val label: String) {
    AUTO("auto", "Híbrido"),
    OLLAMA("ollama", "Ollama"),
    GEMINI("gemini", "Gemini")
}

data class ChatMessage(
    val id: Long,
    val isUser: Boolean,
    val text: String,
    val sources: List<VerifiedSource> = emptyList(),
    val localDocs: List<String> = emptyList(),
    val trace: List<ToolTraceEntry> = emptyList()
)

data class NoctUiState(
    val serverUrl: String = "http://192.168.1.100:8000",
    val token: String = "",
    val provider: Provider = Provider.AUTO,
    val allowWeb: Boolean = true,
    val allowLocalRag: Boolean = true,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val messages: List<ChatMessage> = emptyList()
)

class NoctViewModel(application: Application) : AndroidViewModel(application) {
    private val apiClient = NoctApiClient()

    private val _uiState = MutableStateFlow(NoctUiState())
    val uiState: StateFlow<NoctUiState> = _uiState.asStateFlow()

    fun updateServerUrl(url: String) = _uiState.update { it.copy(serverUrl = url) }
    fun updateToken(token: String) = _uiState.update { it.copy(token = token) }
    fun setProvider(p: Provider) = _uiState.update { it.copy(provider = p, errorMessage = null) }
    fun toggleAllowWeb(enabled: Boolean) = _uiState.update { it.copy(allowWeb = enabled) }
    fun toggleAllowLocalRag(enabled: Boolean) = _uiState.update { it.copy(allowLocalRag = enabled) }

    fun sendQuery(prompt: String) {
        val clean = prompt.trim()
        if (clean.isEmpty() || _uiState.value.isLoading) return

        val userMsg = ChatMessage(System.currentTimeMillis(), true, clean)
        _uiState.update { it.copy(isLoading = true, errorMessage = null, messages = it.messages + userMsg) }

        viewModelScope.launch {
            val state = _uiState.value
            apiClient.askOrchestrator(
                state.serverUrl, clean,
                allowWeb = state.allowWeb,
                allowLocalRag = state.allowLocalRag,
                provider = state.provider.apiValue,
                token = state.token
            ).onSuccess { res ->
                val msg = ChatMessage(System.currentTimeMillis() + 1, false, res.answer, res.verifiedUrls, res.localDocuments, res.toolTrace)
                _uiState.update { it.copy(isLoading = false, messages = it.messages + msg) }
            }.onFailure { err ->
                _uiState.update { it.copy(isLoading = false, errorMessage = err.message ?: "Falha na conexão") }
            }
        }
    }
}
