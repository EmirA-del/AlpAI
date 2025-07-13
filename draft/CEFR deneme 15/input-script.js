// Input Page JavaScript Functionality

class CEFRTextAnalyzer {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.updateAnalyzeButton();
        this.animateTitle();
    }

    initializeElements() {
        // Tab elements
        this.tabButtons = document.querySelectorAll('.tab-button');
        this.tabContents = document.querySelectorAll('.tab-content');
        
        // Input elements
        this.textInput = document.getElementById('text-input');
        this.urlInput = document.getElementById('url-input');
        this.fetchButton = document.querySelector('.fetch-button');
        this.analyzeButton = document.getElementById('analyze-btn');
        
        // Level selector
        this.levelInputs = document.querySelectorAll('input[name="cefr-level"]');
        
        // Preview elements
        this.previewEmpty = document.getElementById('preview-empty');
        this.previewContent = document.getElementById('preview-content');
        this.previewText = document.getElementById('preview-text');
        
        // Stats elements
        this.totalWordsEl = document.getElementById('total-words');
        this.highlightedWordsEl = document.getElementById('highlighted-words');
        this.difficultyPercentageEl = document.getElementById('difficulty-percentage');
        
        // Counter elements
        this.wordCount = document.querySelector('.word-count');
        this.characterCount = document.querySelector('.character-count');
        
        // Current state
        this.currentText = '';
        this.currentLevel = 'B1';
        this.isLoading = false;
    }

    bindEvents() {
        // Tab switching
        this.tabButtons.forEach(button => {
            button.addEventListener('click', (e) => this.switchTab(e.target.dataset.tab));
        });

        // Text input events
        this.textInput.addEventListener('input', () => {
            this.updateWordCount();
            this.updateAnalyzeButton();
            this.showLivePreview();
        });

        // URL input events
        this.urlInput.addEventListener('input', () => this.updateAnalyzeButton());
        this.fetchButton.addEventListener('click', () => this.fetchUrlContent());

        // Level selection
        this.levelInputs.forEach(input => {
            input.addEventListener('change', (e) => {
                this.currentLevel = e.target.value;
                this.updatePreview();
            });
        });

        // Analyze button
        this.analyzeButton.addEventListener('click', () => this.analyzeText());

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.ctrlKey || e.metaKey) {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    if (!this.analyzeButton.disabled) {
                        this.analyzeText();
                    }
                }
            }
        });
    }

    animateTitle() {
        const titleElement = document.querySelector('.animated-text');
        if (titleElement) {
            // Simple typewriter effect
            const text = titleElement.textContent;
            titleElement.textContent = '';
            let i = 0;
            
            const typeWriter = () => {
                if (i < text.length) {
                    titleElement.textContent += text.charAt(i);
                    i++;
                    setTimeout(typeWriter, 100);
                }
            };
            
            setTimeout(typeWriter, 500);
        }
    }

    switchTab(tabName) {
        // Update tab buttons
        this.tabButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tabName);
        });

        // Update tab contents
        this.tabContents.forEach(content => {
            content.classList.toggle('active', content.id === `${tabName}-tab`);
        });

        // Clear inputs when switching tabs
        if (tabName === 'text') {
            this.urlInput.value = '';
        } else {
            this.textInput.value = '';
            this.updateWordCount();
        }

        this.updateAnalyzeButton();
    }

    updateWordCount() {
        const text = this.textInput.value;
        const words = text.trim() ? text.trim().split(/\s+/) : [];
        const wordCount = words.length;
        const charCount = text.length;

        this.wordCount.textContent = `${wordCount} words`;
        this.characterCount.textContent = `${charCount}/3000 characters`;

        // Update color based on limits
        if (wordCount > 500) {
            this.wordCount.style.color = '#dc3545';
        } else if (wordCount > 400) {
            this.wordCount.style.color = '#fd7e14';
        } else {
            this.wordCount.style.color = '#718096';
        }

        if (charCount > 2700) {
            this.characterCount.style.color = '#dc3545';
        } else if (charCount > 2400) {
            this.characterCount.style.color = '#fd7e14';
        } else {
            this.characterCount.style.color = '#718096';
        }
    }

    updateAnalyzeButton() {
        const activeTab = document.querySelector('.tab-button.active').dataset.tab;
        const hasContent = activeTab === 'text' ? 
            this.textInput.value.trim().length > 0 : 
            this.urlInput.value.trim().length > 0;

        this.analyzeButton.disabled = !hasContent || this.isLoading;
    }

    showLivePreview() {
        const text = this.textInput.value.trim();
        if (text && text.length > 50) {
            // Show a simple preview without full analysis
            this.currentText = text;
            this.updatePreview(true);
        } else {
            this.showEmptyPreview();
        }
    }

    showEmptyPreview() {
        this.previewEmpty.style.display = 'block';
        this.previewContent.style.display = 'none';
    }

    updatePreview(isLivePreview = false) {
        if (!this.currentText) {
            this.showEmptyPreview();
            return;
        }

        this.previewEmpty.style.display = 'none';
        this.previewContent.style.display = 'block';

        if (isLivePreview) {
            // Simple preview without highlighting
            this.previewText.innerHTML = `<p>${this.currentText}</p>`;
            const words = this.currentText.trim().split(/\s+/);
            this.totalWordsEl.textContent = words.length;
            this.highlightedWordsEl.textContent = '?';
            this.difficultyPercentageEl.textContent = '?';
        } else {
            // Full analysis with highlighting - only if we have analysis data
            if (this.currentAnalysis) {
                this.displayAnalyzedText();
            } else {
                // Show live preview if no analysis data yet
                this.previewText.innerHTML = `<p>${this.currentText}</p>`;
                const words = this.currentText.trim().split(/\s+/);
                this.totalWordsEl.textContent = words.length;
                this.highlightedWordsEl.textContent = '?';
                this.difficultyPercentageEl.textContent = '?';
            }
        }
    }

    async fetchUrlContent() {
        const url = this.urlInput.value.trim();
        if (!url) return;

        this.fetchButton.disabled = true;
        this.fetchButton.innerHTML = `
            <div class="loading-spinner"></div>
            <span>Fetching...</span>
        `;

        try {
            // Simulate URL content fetching
            await this.simulateUrlFetch(url);
        } catch (error) {
            this.showError('Failed to fetch content from URL. Please try copying and pasting the text directly.');
        }

        this.fetchButton.disabled = false;
        this.fetchButton.innerHTML = `
            <span class="fetch-icon">🔗</span>
            <span>Fetch</span>
        `;
    }

    async simulateUrlFetch(url) {
        // Simulate fetching content (in real implementation, this would call your backend)
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        // Sample fetched content
        const sampleContent = `
        The phenomenon of climate change represents one of the most significant challenges facing humanity in the 21st century. Scientists have extensively documented the correlation between human activities and rising global temperatures. The consequences of this environmental transformation are becoming increasingly apparent across diverse geographical regions.

        Mitigation strategies require comprehensive international cooperation and substantial technological innovations. Governments worldwide are implementing policies to reduce carbon emissions and promote sustainable energy alternatives. However, the complexity of this issue necessitates multifaceted approaches that address both immediate concerns and long-term sustainability goals.
        `;

        this.textInput.value = sampleContent.trim();
        this.switchTab('text');
        this.updateWordCount();
        this.updateAnalyzeButton();
        this.showLivePreview();
    }

    async analyzeText() {
        const activeTab = document.querySelector('.tab-button.active').dataset.tab;
        let textToAnalyze = '';

        if (activeTab === 'text') {
            textToAnalyze = this.textInput.value.trim();
        } else {
            // For URL tab, we would fetch the content first
            const url = this.urlInput.value.trim();
            if (!url) return;
            await this.fetchUrlContent();
            textToAnalyze = this.textInput.value.trim();
        }

        if (!textToAnalyze) return;

        // Check word limit
        const words = textToAnalyze.trim().split(/\s+/);
        if (words.length > 500) {
            this.showError('Text is too long. Please limit to 500 words or less.');
            return;
        }

        this.isLoading = true;
        this.showLoadingState();

        try {
            console.log('🔄 Starting CEFR analysis...');
            // Call the real CEFR analysis API
            const analysis = await this.callCEFRAnalysisAPI(textToAnalyze);
            this.currentText = textToAnalyze;
            this.currentAnalysis = analysis;
            console.log('📊 Analysis completed, displaying results...');
            this.displayAnalyzedText();
        } catch (error) {
            console.error('❌ Analysis error:', error);
            this.showError('Analysis failed. Please check that the CEFR API server is running (python cefr_api.py) or try again later.');
        } finally {
            this.isLoading = false;
            this.hideLoadingState();
        }
    }

    showLoadingState() {
        this.analyzeButton.disabled = true;
        this.analyzeButton.querySelector('.analyze-text').style.display = 'none';
        this.analyzeButton.querySelector('.analyze-loading').style.display = 'flex';
    }

    hideLoadingState() {
        this.analyzeButton.disabled = false;
        this.analyzeButton.querySelector('.analyze-text').style.display = 'inline';
        this.analyzeButton.querySelector('.analyze-loading').style.display = 'none';
        this.updateAnalyzeButton();
    }

    async callCEFRAnalysisAPI(text) {
        const API_BASE_URL = 'http://localhost:5001'; // CEFR API server
        
        try {
            // Add timeout to prevent hanging
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout
            
            const response = await fetch(`${API_BASE_URL}/api/classify`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    target_level: this.currentLevel
                }),
                signal: controller.signal
            });

            clearTimeout(timeoutId);

            if (!response.ok) {
                throw new Error(`API request failed: ${response.status} ${response.statusText}`);
            }

            const result = await response.json();
            
            if (!result.success) {
                throw new Error(result.error || 'Analysis failed');
            }

            console.log('✅ API analysis completed successfully');
            return result.analysis;
        } catch (error) {
            if (error.name === 'AbortError') {
                console.warn('⚠️ API request timed out, falling back to simulation');
                this.showError('Analysis is taking longer than expected. Using offline mode...');
            } else {
                console.warn('⚠️ CEFR API not available, falling back to simulation:', error.message);
            }
            return await this.simulateAnalysis(text);
        }
    }

    async simulateAnalysis(text) {
        // Fallback simulation when API is not available
        await new Promise(resolve => setTimeout(resolve, 2000));

        const words = text.split(/\s+/);
        const wordClassifications = words.map(word => this.simulateWordAnalysis(word));
        
        const challengingWords = wordClassifications.filter(w => w.is_challenging);
        const challengingPercentage = (challengingWords.length / words.length) * 100;
        
        return {
            word_classifications: wordClassifications,
            target_level: this.currentLevel,
            challenging_words_count: challengingWords.length,
            challenging_percentage: Math.round(challengingPercentage * 10) / 10,
            total_words: words.length,
            recommended_level: this.determineRecommendedLevel(words),
            complexity_analysis: {
                num_sentences: text.split(/[.!?]+/).filter(s => s.trim().length > 0).length,
                num_words: words.length,
                avg_words_per_sentence: Math.round((words.length / Math.max(1, text.split(/[.!?]+/).filter(s => s.trim().length > 0).length)) * 10) / 10,
                avg_chars_per_word: Math.round((words.reduce((sum, word) => sum + word.replace(/[^\w]/g, '').length, 0) / words.length) * 10) / 10
            }
        };
    }

    displayAnalyzedText() {
        if (!this.currentAnalysis) {
            console.error('No analysis data available');
            return;
        }

        const analysis = this.currentAnalysis;
        const words = this.currentText.split(/(\s+|[.,;:!?])/); // Split preserving whitespace and punctuation
        
        // Generate highlighted text using the API analysis
        let highlightedText = '';
        let wordIndex = 0;
        
        words.forEach(token => {
            // Skip whitespace and punctuation
            if (/^\s*$/.test(token) || /^[.,;:!?]+$/.test(token)) {
                highlightedText += token;
                return;
            }

            // Get word classification from API result
            if (wordIndex < analysis.word_classifications.length) {
                const wordData = analysis.word_classifications[wordIndex];
                
                // Only highlight words that are challenging (above user's level) with their specific level colors
                if (wordData.is_challenging) {
                    const levelClass = wordData.level.toLowerCase();
                    highlightedText += `<span class="level-${levelClass}" title="CEFR Level: ${wordData.level}" data-word="${wordData.word}">${token}</span>`;
                } else {
                    // Words at or below user's level remain uncolored
                    highlightedText += token;
                }
                
                wordIndex++;
            } else {
                highlightedText += token;
            }
        });

        // Update preview with highlighted text
        this.previewText.innerHTML = `<p>${highlightedText}</p>`;
        
        // Update stats from API analysis
        this.totalWordsEl.textContent = analysis.total_words;
        this.highlightedWordsEl.textContent = analysis.challenging_words_count;
        this.difficultyPercentageEl.textContent = `${analysis.challenging_percentage}%`;

        // Add click handlers for highlighted words
        this.addWordClickHandlers();
        
    }

    simulateWordAnalysis(word) {
        // Remove punctuation for analysis
        const cleanWord = word.replace(/[^\w]/g, '').toLowerCase();
        
        // Enhanced simulation based on word length and complexity for fallback
        const commonWords = ['the', 'and', 'a', 'to', 'of', 'in', 'is', 'you', 'that', 'it', 'he', 'was', 'for', 'on', 'are', 'as', 'with', 'his', 'they', 'i', 'at', 'be', 'this', 'have', 'from', 'or', 'one', 'had', 'by', 'word', 'but', 'not', 'what', 'all', 'were', 'we', 'when', 'your', 'can', 'said', 'there', 'each', 'which', 'she', 'do', 'how', 'their', 'if', 'will', 'up', 'other', 'about', 'out', 'many', 'then', 'them', 'these', 'so', 'some', 'her', 'would', 'make', 'like', 'into', 'him', 'has', 'two', 'more', 'go', 'no', 'way', 'could', 'my', 'than', 'first', 'been', 'call', 'who', 'its', 'now', 'find', 'long', 'down', 'day', 'did', 'get', 'come', 'made', 'may', 'part'];
        
        const intermediateWords = ['comfortable', 'important', 'different', 'beautiful', 'interesting', 'understand', 'remember', 'explain', 'believe', 'necessary'];
        const advancedWords = ['contemplating', 'philosophical', 'implications', 'unprecedented', 'sophisticated', 'comprehensive', 'methodology', 'implementation'];
        
        let level;
        if (commonWords.includes(cleanWord)) {
            level = 'A1';
        } else if (cleanWord.length <= 4) {
            level = 'A2';
        } else if (intermediateWords.includes(cleanWord) || cleanWord.length <= 6) {
            level = 'B1';
        } else if (cleanWord.length <= 8) {
            level = 'B2';
        } else if (advancedWords.includes(cleanWord) || cleanWord.length > 10) {
            level = 'C1';
        } else {
            level = 'B2';
        }

        const levelOrder = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
        const currentLevelIndex = levelOrder.indexOf(this.currentLevel);
        const wordLevelIndex = levelOrder.indexOf(level);
        
        return { 
            word: cleanWord, 
            level: level,
            is_challenging: wordLevelIndex > currentLevelIndex
        };
    }

    shouldHighlightWord(wordLevel) {
        const levelOrder = ['A1', 'A2', 'B1', 'B2', 'C1'];
        const currentLevelIndex = levelOrder.indexOf(this.currentLevel);
        const wordLevelIndex = levelOrder.indexOf(wordLevel);
        
        return wordLevelIndex > currentLevelIndex;
    }

    addWordClickHandlers() {
        // Add click handlers for highlighted words to show detailed information
        const highlightedWords = this.previewText.querySelectorAll('[data-word]');
        
        highlightedWords.forEach(wordElement => {
            wordElement.addEventListener('click', (e) => {
                const word = e.target.getAttribute('data-word');
                const level = e.target.title;
                this.showWordDetails(word, level, e.target);
            });
            
            // Add hover effect
            wordElement.style.cursor = 'pointer';
        });
    }

    async showWordDetails(word, level, element) {
        // Create a simple tooltip or modal showing word details
        const existingTooltip = document.querySelector('.word-tooltip');
        if (existingTooltip) {
            existingTooltip.remove();
        }

        const tooltip = document.createElement('div');
        tooltip.className = 'word-tooltip';
        tooltip.innerHTML = `
            <div class="tooltip-content">
                <strong>${word}</strong><br>
                ${level}<br>
                <div class="definition-loading">🔄 Loading definition...</div>
                <small>Click anywhere to close</small>
            </div>
        `;

        // Position tooltip
        tooltip.style.cssText = `
            position: absolute;
            background: #333;
            color: white;
            padding: 12px;
            border-radius: 8px;
            font-size: 14px;
            z-index: 1000;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            pointer-events: none;
            max-width: 300px;
            line-height: 1.4;
        `;

        // Position tooltip near the clicked word
        const rect = element.getBoundingClientRect();
        tooltip.style.left = `${rect.left + window.scrollX}px`;
        tooltip.style.top = `${rect.bottom + window.scrollY + 5}px`;

        document.body.appendChild(tooltip);
        
        // Load definition asynchronously
        try {
            const definition = await this.getWordDefinition(word);
            const definitionDiv = tooltip.querySelector('.definition-loading');
            if (definitionDiv && definition) {
                definitionDiv.innerHTML = `<em>"${definition}"</em>`;
                definitionDiv.className = 'definition-text';
            }
        } catch (error) {
            console.warn('Failed to load definition for', word, error);
            const definitionDiv = tooltip.querySelector('.definition-loading');
            if (definitionDiv) {
                definitionDiv.innerHTML = '<em>Definition not available</em>';
                definitionDiv.className = 'definition-text';
            }
        }

        // Remove tooltip when clicking anywhere
        const removeTooltip = () => {
            tooltip.remove();
            document.removeEventListener('click', removeTooltip);
        };
        
        setTimeout(() => {
            document.addEventListener('click', removeTooltip);
        }, 100);
    }

    async getWordDefinition(word) {
        try {
            const response = await fetch('http://localhost:5001/api/word-level', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ word: word })
            });

            if (response.ok) {
                const data = await response.json();
                return data.definition || 'Definition not available';
            } else {
                return 'Definition not available';
            }
        } catch (error) {
            console.warn('Failed to fetch definition:', error);
            return 'Definition not available';
        }
    }

    determineRecommendedLevel(words) {
        // Simple recommendation based on word length distribution
        const avgLength = words.reduce((sum, word) => sum + word.replace(/[^\w]/g, '').length, 0) / words.length;
        
        if (avgLength < 4) return 'A2';
        if (avgLength < 5) return 'B1';
        if (avgLength < 6) return 'B2';
        return 'C1';
    }

    showError(message) {
        // Enhanced error display with better UX
        const existingError = document.querySelector('.error-notification');
        if (existingError) {
            existingError.remove();
        }

        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-notification';
        errorDiv.innerHTML = `
            <div class="error-content">
                <span class="error-icon">⚠️</span>
                <span class="error-message">${message}</span>
                <button class="error-close" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
        `;
        
        errorDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #dc3545;
            color: white;
            padding: 16px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            z-index: 1000;
            max-width: 400px;
            animation: slideIn 0.3s ease;
        `;

        document.body.appendChild(errorDiv);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentElement) {
                errorDiv.remove();
            }
        }, 5000);
    }
}

// Initialize the analyzer when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new CEFRTextAnalyzer();
});

// Navigation functionality (inherited from main site)
document.addEventListener('DOMContentLoaded', function() {
    // Mobile menu toggle
    const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');

    if (hamburger && navMenu) {
        hamburger.addEventListener('click', function() {
            hamburger.classList.toggle('active');
            navMenu.classList.toggle('active');
        });
    }

    // Smooth scrolling for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

// Add some interactive effects
document.addEventListener('DOMContentLoaded', function() {
    // Add hover effects to cards
    const cards = document.querySelectorAll('.level-selector-card, .input-method-card, .preview-card');
    
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-4px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(-2px)';
        });
    });

    // Add interactive effects to level options
    const levelOptions = document.querySelectorAll('.level-option');
    
    levelOptions.forEach(option => {
        option.addEventListener('mouseenter', function() {
            if (!this.previousElementSibling.checked) {
                this.style.transform = 'scale(1.02)';
            }
        });
        
        option.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });
}); 