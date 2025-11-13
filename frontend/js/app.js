class CFGParserApp {
    constructor() {
        this.currentTheme = 'default';
        this.isDetailedView = true;
        this.lastParseResult = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadUserPreferences();
        this.initializeVisualizer();
        this.loadExamples();
        this.checkBackendHealth();
    }

    setupEventListeners() {
        // Parse button
        document.getElementById('parseBtn').addEventListener('click', () => this.parseExpression());
        
        // Expression input
        const expressionInput = document.getElementById('expressionInput');
        expressionInput.addEventListener('input', () => this.validateExpression());
        expressionInput.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                this.parseExpression();
            }
        });

        // Example selector
        document.getElementById('exampleSelect').addEventListener('change', (e) => {
            if (e.target.value) {
                expressionInput.value = e.target.value;
                this.validateExpression();
            }
        });

        // Animation controls
        document.getElementById('playBtn').addEventListener('click', () => this.playAnimation());
        document.getElementById('pauseBtn').addEventListener('click', () => this.pauseAnimation());
        document.getElementById('resetBtn').addEventListener('click', () => this.resetAnimation());

        // Control sliders
        document.getElementById('speedSlider').addEventListener('input', (e) => {
            const speed = parseFloat(e.target.value);
            document.getElementById('speedValue').textContent = `${speed}x`;
            if (visualizer) visualizer.setAnimationSpeed(speed);
            this.savePreference('animationSpeed', speed);
        });

        document.getElementById('nodeSizeSlider').addEventListener('input', (e) => {
            const size = parseInt(e.target.value);
            document.getElementById('nodeSizeValue').textContent = `${size}px`;
            if (visualizer) visualizer.setNodeSize(size);
            this.savePreference('nodeSize', size);
        });

        // Theme controls
        document.getElementById('themeToggle').addEventListener('click', () => this.toggleTheme());
        document.getElementById('themeSelect').addEventListener('change', (e) => {
            this.setTheme(e.target.value);
        });

        // View toggle
        document.getElementById('detailedViewBtn').addEventListener('click', () => this.setDetailedView(true));
        document.getElementById('compactViewBtn').addEventListener('click', () => this.setDetailedView(false));

        // Help modal
        document.getElementById('helpBtn').addEventListener('click', () => this.showHelp());
        document.getElementById('closeHelp').addEventListener('click', () => this.hideHelp());
        
        // Modal close on escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.hideHelp();
            }
        });

        // Modal close on backdrop click
        document.getElementById('helpModal').addEventListener('click', (e) => {
            if (e.target.id === 'helpModal') {
                this.hideHelp();
            }
        });
    }

    initializeVisualizer() {
        visualizer = new ParseTreeVisualizer('treeVisualization');
        visualizer.showPlaceholder();
    }

    async loadExamples() {
        try {
            const response = await api.getExamples();
            const select = document.getElementById('exampleSelect');
            
            response.examples.forEach(example => {
                const option = document.createElement('option');
                option.value = example;
                option.textContent = example;
                select.appendChild(option);
            });
        } catch (error) {
            console.error('Failed to load examples:', error);
        }
    }

    async checkBackendHealth() {
        try {
            const health = await api.checkHealth();
            if (!health.parser_ready) {
                this.showError('Backend parser is not ready. Please check the server.');
            }
        } catch (error) {
            this.showError('Cannot connect to backend server. Please ensure it is running on port 5000.');
        }
    }

    validateExpression() {
        const input = document.getElementById('expressionInput');
        const indicator = document.getElementById('validationIndicator');
        const expression = input.value.trim();

        if (!expression) {
            indicator.className = 'validation-indicator';
            return;
        }

        // Basic validation - check for valid tokens (including parentheses without spaces)
        const validTokens = /^[a-zA-Z_][a-zA-Z0-9_]*|\d+|[+*()]|\s/;
        const allValid = expression.split('').every(char => 
            validTokens.test(char) || char === ' '
        );
        
        if (allValid && /^[\w\s+*()]+$/.test(expression)) {
            indicator.className = 'validation-indicator valid';
            indicator.innerHTML = '<i class="fas fa-check"></i>';
        } else {
            indicator.className = 'validation-indicator invalid';
            indicator.innerHTML = '<i class="fas fa-times"></i>';
        }
    }

    async parseExpression() {
        const expression = document.getElementById('expressionInput').value.trim();
        if (!expression) {
            this.showError('Please enter an expression to parse.');
            return;
        }

        const parseBtn = document.getElementById('parseBtn');
        const originalText = parseBtn.innerHTML;
        
        try {
            // Show loading state
            parseBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Parsing...';
            parseBtn.disabled = true;

            const result = await api.parseExpression(expression);
            this.lastParseResult = result;
            
            this.displayParseResult(result);
            
            if (result.success && result.tree) {
                visualizer.visualizeTree(result.tree, true);
            } else {
                visualizer.showPlaceholder();
            }

        } catch (error) {
            this.showError(`Parse failed: ${error.message}`);
            visualizer.showPlaceholder();
        } finally {
            parseBtn.innerHTML = originalText;
            parseBtn.disabled = false;
        }
    }

    displayParseResult(result) {
        const outputContent = document.getElementById('outputContent');
        
        if (result.success) {
            const output = this.isDetailedView ? 
                this.formatDetailedOutput(result) : 
                this.formatCompactOutput(result);
            
            outputContent.innerHTML = `
                <div class="success-message">
                    <i class="fas fa-check-circle" style="color: var(--secondary);"></i>
                    <strong>Parsing Successful!</strong>
                </div>
                ${output}
            `;
        } else {
            outputContent.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle" style="color: #ef4444;"></i>
                    <strong>Parsing Failed</strong>
                </div>
                <div class="error-details">
                    Expression: <code>${result.expression}</code><br>
                    Error: ${result.error || 'Unknown parsing error'}
                </div>
            `;
        }
    }

    formatDetailedOutput(result) {
        return `
            <div class="parse-details">
                <h4>Expression:</h4>
                <code>${result.expression}</code>
                
                <h4>Parse Tree Structure:</h4>
                <pre>${this.formatTreeStructure(result.tree, 0)}</pre>
                
                <h4>Parsing Steps:</h4>
                <div class="steps-list">
                    ${result.steps && result.steps.length > 0 ? 
                        result.steps.map((step, i) => `<div class="step">${i + 1}. ${step}</div>`).join('') :
                        '<div class="step">Detailed steps not available</div>'
                    }
                </div>
            </div>
        `;
    }

    formatCompactOutput(result) {
        return `
            <div class="compact-output">
                <strong>Expression:</strong> <code>${result.expression}</code><br>
                <strong>Result:</strong> Parse tree generated successfully<br>
                <strong>Nodes:</strong> ${this.countNodes(result.tree)}
            </div>
        `;
    }

    formatTreeStructure(node, depth) {
        if (!node) return '';
        
        const indent = '  '.repeat(depth);
        let result = `${indent}${node.symbol}\n`;
        
        if (node.children && node.children.length > 0) {
            node.children.forEach(child => {
                result += this.formatTreeStructure(child, depth + 1);
            });
        }
        
        return result;
    }

    countNodes(node) {
        if (!node) return 0;
        let count = 1;
        if (node.children) {
            node.children.forEach(child => {
                count += this.countNodes(child);
            });
        }
        return count;
    }

    playAnimation() {
        if (visualizer && this.lastParseResult && this.lastParseResult.success) {
            if (!visualizer.isAnimating) {
                visualizer.visualizeTree(this.lastParseResult.tree, true);
            } else {
                visualizer.resumeAnimation();
            }
        }
    }

    pauseAnimation() {
        if (visualizer) {
            visualizer.pauseAnimation();
        }
    }

    resetAnimation() {
        if (visualizer && this.lastParseResult && this.lastParseResult.success) {
            visualizer.resetAnimation();
        }
    }

    setDetailedView(detailed) {
        this.isDetailedView = detailed;
        
        document.getElementById('detailedViewBtn').classList.toggle('active', detailed);
        document.getElementById('compactViewBtn').classList.toggle('active', !detailed);
        
        if (this.lastParseResult) {
            this.displayParseResult(this.lastParseResult);
        }
        
        this.savePreference('detailedView', detailed);
    }

    toggleTheme() {
        const themes = ['default', 'dark', 'neon', 'pastel'];
        const currentIndex = themes.indexOf(this.currentTheme);
        const nextTheme = themes[(currentIndex + 1) % themes.length];
        this.setTheme(nextTheme);
    }

    setTheme(theme) {
        this.currentTheme = theme;
        document.documentElement.setAttribute('data-theme', theme);
        document.getElementById('themeSelect').value = theme;
        
        const themeIcon = document.querySelector('#themeToggle i');
        const icons = {
            'default': 'fa-sun',
            'dark': 'fa-moon',
            'neon': 'fa-bolt',
            'pastel': 'fa-palette'
        };
        
        themeIcon.className = `fas ${icons[theme] || 'fa-sun'}`;
        this.savePreference('theme', theme);
    }

    showHelp() {
        document.getElementById('helpModal').style.display = 'block';
    }

    hideHelp() {
        document.getElementById('helpModal').style.display = 'none';
    }

    showError(message) {
        const outputContent = document.getElementById('outputContent');
        outputContent.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-triangle" style="color: #ef4444;"></i>
                <strong>Error:</strong> ${message}
            </div>
        `;
    }

    savePreference(key, value) {
        try {
            localStorage.setItem(`cfgParser_${key}`, JSON.stringify(value));
        } catch (error) {
            console.warn('Failed to save preference:', error);
        }
    }

    loadPreference(key, defaultValue) {
        try {
            const saved = localStorage.getItem(`cfgParser_${key}`);
            return saved ? JSON.parse(saved) : defaultValue;
        } catch (error) {
            console.warn('Failed to load preference:', error);
            return defaultValue;
        }
    }

    loadUserPreferences() {
        // Load theme
        const savedTheme = this.loadPreference('theme', 'default');
        this.setTheme(savedTheme);

        // Load animation speed
        const savedSpeed = this.loadPreference('animationSpeed', 1);
        document.getElementById('speedSlider').value = savedSpeed;
        document.getElementById('speedValue').textContent = `${savedSpeed}x`;

        // Load node size
        const savedNodeSize = this.loadPreference('nodeSize', 40);
        document.getElementById('nodeSizeSlider').value = savedNodeSize;
        document.getElementById('nodeSizeValue').textContent = `${savedNodeSize}px`;

        // Load view preference
        const savedDetailedView = this.loadPreference('detailedView', true);
        this.setDetailedView(savedDetailedView);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new CFGParserApp();
});