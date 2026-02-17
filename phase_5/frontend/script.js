// Phase 5 RAG Chatbot Testing Interface JavaScript

class ChatInterface {
    constructor() {
        this.apiBase = 'http://localhost:8080';  // Fixed backend port
        this.isConnected = false;
        this.currentSessionId = this.generateSessionId();
        this.messageHistory = [];
        
        this.initializeElements();
        this.attachEventListeners();
        this.checkConnection();
        this.loadTestScenarios();
        this.startHealthChecks();
    }
    
    initializeElements() {
        // Chat elements
        this.chatMessages = document.getElementById('chat-messages');
        this.messageInput = document.getElementById('message-input');
        this.sendButton = document.getElementById('send-button');
        
        // Status elements
        this.connectionStatus = document.getElementById('connection-status');
        this.statusText = document.getElementById('status-text');
        this.ragStatus = document.getElementById('rag-status');
        this.llmStatus = document.getElementById('llm-status');
        this.dataStatus = document.getElementById('data-status');
        
        // Sidebar elements
        this.testScenariosBtn = document.getElementById('test-scenarios-btn');
        this.clearChatBtn = document.getElementById('clear-chat-btn');
        this.healthCheckBtn = document.getElementById('health-check-btn');
        this.runIntegrationTestBtn = document.getElementById('run-integration-test');
        
        // Metrics elements
        this.responseTime = document.getElementById('response-time');
        this.confidenceScore = document.getElementById('confidence-score');
        this.sourcesCount = document.getElementById('sources-count');
        
        // Modal elements
        this.scenariosModal = document.getElementById('scenarios-modal');
        this.loadingOverlay = document.getElementById('loading-overlay');
    }
    
    attachEventListeners() {
        // Chat functionality
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Sidebar buttons
        this.testScenariosBtn.addEventListener('click', () => this.showTestScenarios());
        this.clearChatBtn.addEventListener('click', () => this.clearChat());
        this.healthCheckBtn.addEventListener('click', () => this.performHealthCheck());
        this.runIntegrationTestBtn.addEventListener('click', () => this.runIntegrationTest());
        
        // Modal close
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                e.target.style.display = 'none';
            }
        });
    }
    
    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
    
    async checkConnection() {
        try {
            const response = await fetch(`${this.apiBase}/health`);
            const data = await response.json();
            
            if (response.ok) {
                this.updateConnectionStatus(true);
                this.updateSystemStatus(data.components);
            } else {
                this.updateConnectionStatus(false);
            }
        } catch (error) {
            console.error('Connection check failed:', error);
            this.updateConnectionStatus(false);
            this.addMessage('Backend server is not responding. Please check if the server is running on port 8080.', 'bot', {
                error: error.message
            });
        }
    }
    
    updateConnectionStatus(connected) {
        this.isConnected = connected;
        
        if (connected) {
            this.connectionStatus.className = 'status-dot online';
            this.statusText.textContent = 'Connected';
        } else {
            this.connectionStatus.className = 'status-dot offline';
            this.statusText.textContent = 'Disconnected';
        }
        
        this.sendButton.disabled = !connected;
        this.messageInput.disabled = !connected;
    }
    
    updateSystemStatus(components) {
        // Update RAG Pipeline status
        if (components.rag_pipeline !== undefined) {
            this.ragStatus.textContent = components.rag_pipeline ? 'Online' : 'Offline';
            this.ragStatus.className = `status-value ${components.rag_pipeline ? 'online' : 'offline'}`;
        }
        
        // Update LLM Service status
        if (components.llm_service !== undefined) {
            this.llmStatus.textContent = components.llm_service ? 'Online' : 'Offline';
            this.llmStatus.className = `status-value ${components.llm_service ? 'online' : 'offline'}`;
        }
        
        // Update Data Integration status
        if (components.data_integration !== undefined) {
            this.dataStatus.textContent = components.data_integration ? 'Online' : 'Offline';
            this.dataStatus.className = `status-value ${components.data_integration ? 'online' : 'offline'}`;
        }
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message || !this.isConnected) return;
        
        // Add user message to chat
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        
        // Show loading
        this.showLoading();
        
        try {
            const startTime = Date.now();
            
            const response = await fetch(`${this.apiBase}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    preferences: {},
                    use_llm: true,
                    session_id: this.currentSessionId
                })
            });
            
            const data = await response.json();
            const endTime = Date.now();
            
            if (response.ok) {
                this.addMessage(data.response, 'bot', {
                    sources: data.sources,
                    confidence: data.confidence,
                    processingTime: data.processing_time,
                    timestamp: data.timestamp
                });
                
                this.updateMetrics(endTime - startTime, data.confidence, data.sources.length);
            } else {
                this.addMessage('Sorry, I encountered an error processing your request.', 'bot', {
                    error: data.detail || 'Unknown error'
                });
            }
        } catch (error) {
            console.error('Send message failed:', error);
            this.addMessage('Sorry, I\'m having trouble connecting to the server. Please try again later.', 'bot', {
                error: error.message
            });
        } finally {
            this.hideLoading();
        }
    }
    
    addMessage(content, type, metadata = {}) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message fade-in`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = type === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        
        // Convert URLs to links and format content
        const formattedContent = this.formatMessage(content);
        messageContent.innerHTML = formattedContent;
        
        // Add metadata if available
        if (Object.keys(metadata).length > 0) {
            const metadataDiv = document.createElement('div');
            metadataDiv.className = 'message-metadata';
            
            let metadataHtml = '';
            
            if (metadata.sources && metadata.sources.length > 0) {
                metadataHtml += `<div class="message-sources">`;
                metadata.sources.forEach(source => {
                    const sourceName = source.name || source.type || 'Unknown';
                    metadataHtml += `<span class="source-tag">${sourceName}</span>`;
                });
                metadataHtml += `</div>`;
            }
            
            if (metadata.confidence !== undefined) {
                metadataHtml += `<span>Confidence: ${(metadata.confidence * 100).toFixed(1)}%</span>`;
            }
            
            if (metadata.processingTime !== undefined) {
                metadataHtml += `<span>Time: ${metadata.processingTime.toFixed(2)}s</span>`;
            }
            
            if (metadata.error) {
                metadataHtml += `<span class="text-error">Error: ${metadata.error}</span>`;
            }
            
            metadataDiv.innerHTML = metadataHtml;
            messageContent.appendChild(metadataDiv);
        }
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(messageContent);
        
        this.chatMessages.appendChild(messageDiv);
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        
        // Store in history
        this.messageHistory.push({
            content,
            type,
            metadata,
            timestamp: new Date().toISOString()
        });
    }
    
    formatMessage(content) {
        // Convert URLs to links
        const urlRegex = /(https?:\/\/[^\s]+)/g;
        content = content.replace(urlRegex, '<a href="$1" target="_blank">$1</a>');
        
        // Convert line breaks to <br>
        content = content.replace(/\n/g, '<br>');
        
        // Bold text between ** **
        content = content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Italic text between * *
        content = content.replace(/\*(.*?)\*/g, '<em>$1</em>');
        
        return content;
    }
    
    updateMetrics(responseTime, confidence, sourcesCount) {
        this.responseTime.textContent = `${responseTime}ms`;
        this.confidenceScore.textContent = `${(confidence * 100).toFixed(1)}%`;
        this.sourcesCount.textContent = sourcesCount;
    }
    
    async loadTestScenarios() {
        try {
            const response = await fetch(`${this.apiBase}/test/scenarios`);
            const data = await response.json();
            
            if (response.ok) {
                this.displayTestScenarios(data.scenarios);
            } else {
                console.error('Failed to load test scenarios:', response.status);
                // Use fallback scenarios
                this.displayTestScenarios([
                    {
                        "id": "destination_query",
                        "name": "Destination Recommendation",
                        "query": "What are the best destinations in India for heritage tourism?",
                        "expected_type": "destination_recommendations"
                    },
                    {
                        "id": "itinerary_query", 
                        "name": "Itinerary Planning",
                        "query": "Create a 3-day itinerary for Rajasthan",
                        "expected_type": "itinerary_plan"
                    }
                ]);
            }
        } catch (error) {
            console.error('Failed to load test scenarios:', error);
            // Use fallback scenarios
            this.displayTestScenarios([
                {
                    "id": "destination_query",
                    "name": "Destination Recommendation", 
                    "query": "What are the best destinations in India for heritage tourism?",
                    "expected_type": "destination_recommendations"
                },
                {
                    "id": "itinerary_query",
                    "name": "Itinerary Planning",
                    "query": "Create a 3-day itinerary for Rajasthan", 
                    "expected_type": "itinerary_plan"
                }
            ]);
        }
    }
    
    displayTestScenarios(scenarios) {
        const scenariosList = document.getElementById('test-scenarios');
        scenariosList.innerHTML = '';
        
        scenarios.forEach(scenario => {
            const scenarioItem = document.createElement('div');
            scenarioItem.className = 'scenario-item';
            scenarioItem.innerHTML = `
                <div class="scenario-name">${scenario.name}</div>
                <div class="scenario-type">${scenario.expected_type}</div>
            `;
            scenarioItem.addEventListener('click', () => {
                this.messageInput.value = scenario.query;
                this.messageInput.focus();
            });
            scenariosList.appendChild(scenarioItem);
        });
    }
    
    showTestScenarios() {
        this.loadTestScenarios().then(() => {
            this.scenariosModal.style.display = 'block';
        });
    }
    
    clearChat() {
        // Keep only welcome message
        const welcomeMessage = this.chatMessages.querySelector('.welcome-message');
        this.chatMessages.innerHTML = '';
        if (welcomeMessage) {
            this.chatMessages.appendChild(welcomeMessage);
        }
        this.messageHistory = [];
    }
    
    async performHealthCheck() {
        this.showLoading();
        try {
            const response = await fetch(`${this.apiBase}/health`);
            const data = await response.json();
            
            if (response.ok) {
                this.updateConnectionStatus(true);
                this.updateSystemStatus(data.components);
                this.addMessage('System health check completed successfully!', 'bot', {
                    status: data.status,
                    components: data.components
                });
            } else {
                this.addMessage('Health check failed. Please check the system status.', 'bot', {
                    error: 'Health check failed'
                });
            }
        } catch (error) {
            console.error('Health check failed:', error);
            this.addMessage('Health check failed. Unable to connect to the server.', 'bot', {
                error: error.message
            });
        } finally {
            this.hideLoading();
        }
    }
    
    async runIntegrationTest() {
        this.showLoading();
        this.runIntegrationTestBtn.disabled = true;
        
        try {
            const response = await fetch(`${this.apiBase}/test/integration`, {
                method: 'POST'
            });
            const data = await response.json();
            
            if (response.ok) {
                this.displayTestResults(data.test_results);
                this.addMessage(`Integration test completed with status: ${data.overall_status}`, 'bot', {
                    testResults: data.test_results,
                    overallStatus: data.overall_status
                });
            } else {
                this.addMessage('Integration test failed. Please check the system logs.', 'bot', {
                    error: 'Integration test failed'
                });
            }
        } catch (error) {
            console.error('Integration test failed:', error);
            this.addMessage('Integration test failed. Unable to connect to the server.', 'bot', {
                error: error.message
            });
        } finally {
            this.hideLoading();
            this.runIntegrationTestBtn.disabled = false;
        }
    }
    
    displayTestResults(testResults) {
        const testResultsDiv = document.getElementById('test-results');
        testResultsDiv.innerHTML = '';
        
        Object.entries(testResults).forEach(([testName, result]) => {
            const resultItem = document.createElement('div');
            resultItem.className = `test-result-item ${result.status || 'unknown'}`;
            
            let content = `<strong>${testName}:</strong> ${result.status || 'Unknown'}`;
            
            if (result.response_length) {
                content += ` (${result.response_length} chars)`;
            }
            
            if (result.sources_count) {
                content += ` (${result.sources_count} sources)`;
            }
            
            if (result.error) {
                content += ` - Error: ${result.error}`;
            }
            
            if (result.files) {
                const fileStatus = Object.entries(result.files)
                    .map(([file, exists]) => `${file}: ${exists ? '✓' : '✗'}`)
                    .join(', ');
                content += `<br><small>${fileStatus}</small>`;
            }
            
            resultItem.innerHTML = content;
            testResultsDiv.appendChild(resultItem);
        });
    }
    
    showLoading() {
        this.loadingOverlay.classList.remove('hidden');
        this.sendButton.disabled = true;
        this.messageInput.disabled = true;
    }
    
    hideLoading() {
        this.loadingOverlay.classList.add('hidden');
        this.sendButton.disabled = !this.isConnected;
        this.messageInput.disabled = !this.isConnected;
    }
    
    startHealthChecks() {
        // Check health every 30 seconds
        setInterval(() => {
            this.checkConnection();
        }, 30000);
        
        // Check data status every 60 seconds
        setInterval(() => {
            this.checkDataStatus();
        }, 60000);
    }
    
    async checkDataStatus() {
        try {
            const response = await fetch(`${this.apiBase}/data/status`);
            const data = await response.json();
            
            if (response.ok) {
                // Update data integration status based on file availability
                const allDataAvailable = Object.values(data.phase_1_data).every(status => status);
                this.dataStatus.textContent = allDataAvailable ? 'Online' : 'Partial';
                this.dataStatus.className = `status-value ${allDataAvailable ? 'online' : 'unknown'}`;
            }
        } catch (error) {
            console.error('Data status check failed:', error);
        }
    }
}

// Utility functions
function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Initialize the chat interface when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chatInterface = new ChatInterface();
    
    // Add some keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + K to clear chat
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            window.chatInterface.clearChat();
        }
        
        // Ctrl/Cmd + H for health check
        if ((e.ctrlKey || e.metaKey) && e.key === 'h') {
            e.preventDefault();
            window.chatInterface.performHealthCheck();
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal').forEach(modal => {
                modal.style.display = 'none';
            });
        }
    });
    
    // Show welcome message after a short delay
    setTimeout(() => {
        const welcomeMessage = document.querySelector('.welcome-message .message-content');
        if (welcomeMessage) {
            welcomeMessage.style.opacity = '0';
            welcomeMessage.style.transform = 'translateY(20px)';
            
            setTimeout(() => {
                welcomeMessage.style.transition = 'all 0.5s ease';
                welcomeMessage.style.opacity = '1';
                welcomeMessage.style.transform = 'translateY(0)';
            }, 100);
        }
    }, 500);
});

// Error handling
window.addEventListener('error', (e) => {
    console.error('JavaScript error:', e.error);
});

window.addEventListener('unhandledrejection', (e) => {
    console.error('Unhandled promise rejection:', e.reason);
});
