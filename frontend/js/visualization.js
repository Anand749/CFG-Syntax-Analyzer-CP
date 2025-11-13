class ParseTreeVisualizer {
    constructor(containerId) {
        this.container = d3.select(`#${containerId}`);
        this.svg = null;
        this.width = 0;
        this.height = 0;
        this.nodeSize = 40;
        this.animationSpeed = 1;
        this.isAnimating = false;
        this.isPaused = false;
        this.currentStep = 0;
        this.totalSteps = 0;
        this.animationData = [];
        this.treeData = null;
    }

    initialize() {
        this.container.selectAll('*').remove();
        
        const containerRect = this.container.node().getBoundingClientRect();
        this.width = containerRect.width || 800;
        this.height = containerRect.height || 400;

        this.svg = this.container
            .append('svg')
            .attr('width', this.width)
            .attr('height', this.height)
            .style('background', 'var(--bg-secondary)')
            .style('border-radius', '12px');

        // Add zoom and pan
        const zoom = d3.zoom()
            .scaleExtent([0.1, 3])
            .on('zoom', (event) => {
                this.treeGroup.attr('transform', event.transform);
            });

        this.svg.call(zoom);
        this.treeGroup = this.svg.append('g').attr('class', 'tree-group');
    }

    setNodeSize(size) {
        this.nodeSize = size;
    }

    setAnimationSpeed(speed) {
        this.animationSpeed = speed;
    }

    visualizeTree(treeData, animated = true) {
        if (!treeData) {
            this.showPlaceholder();
            return;
        }

        this.treeData = treeData;
        this.initialize();
        this.calculateOptimalLayout(treeData);
        
        if (animated) {
            this.prepareAnimation(treeData);
            this.startAnimation();
        } else {
            this.renderStaticTree(treeData);
        }
    }

    prepareAnimation(treeData) {
        this.animationData = [];
        this.currentStep = 0;
        this.collectAnimationSteps(treeData, 0, null);
        this.totalSteps = this.animationData.length;
    }

    collectAnimationSteps(node, depth, parent) {
        if (!node) return;

        const nodeId = `node-${this.animationData.length}`;
        const nodeData = {
            id: nodeId,
            symbol: node.symbol,
            depth: depth,
            parent: parent
        };

        this.animationData.push(nodeData);

        if (node.children && node.children.length > 0) {
            node.children.forEach(child => {
                this.collectAnimationSteps(child, depth + 1, nodeId);
            });
        }
    }

    startAnimation() {
        if (this.isAnimating) return;
        
        this.isAnimating = true;
        this.isPaused = false;
        this.currentStep = 0;
        this.animateStep();
    }

    pauseAnimation() {
        this.isPaused = true;
    }

    resumeAnimation() {
        if (this.isAnimating && this.isPaused) {
            this.isPaused = false;
            this.animateStep();
        }
    }

    resetAnimation() {
        this.isAnimating = false;
        this.isPaused = false;
        this.currentStep = 0;
        if (this.treeData) {
            this.initialize();
            this.renderStaticTree(this.treeData);
        } else {
            this.showPlaceholder();
        }
    }

    animateStep() {
        if (!this.isAnimating || this.isPaused || this.currentStep >= this.totalSteps) {
            if (this.currentStep >= this.totalSteps) {
                this.isAnimating = false;
            }
            return;
        }

        const currentNodes = this.animationData.slice(0, this.currentStep + 1);
        this.renderAnimationStep(currentNodes);
        
        this.currentStep++;
        
        setTimeout(() => {
            this.animateStep();
        }, 800 / this.animationSpeed);
    }

    renderAnimationStep(currentNodes) {
        const treeHierarchy = this.buildTreeHierarchy(currentNodes);
        if (!treeHierarchy) return;

        // Clear and render current step
        this.treeGroup.selectAll('*').remove();
        
        const hierarchy = d3.hierarchy(treeHierarchy);
        const treeLayout = d3.tree().size([this.width - 100, this.height - 100]);
        const tree = treeLayout(hierarchy);
        
        const g = this.treeGroup.attr('transform', `translate(50, 50)`);
        
        // Animate links
        if (tree.links().length > 0) {
            g.selectAll('.link')
                .data(tree.links())
                .enter()
                .append('path')
                .attr('class', 'link')
                .attr('fill', 'none')
                .attr('stroke', '#94a3b8')
                .attr('stroke-width', 2)
                .attr('d', d3.linkVertical().x(d => d.x).y(d => d.y))
                .style('opacity', 0)
                .transition()
                .duration(200)
                .style('opacity', 1);
        }
        
        // Animate nodes
        const nodeGroups = g.selectAll('.node')
            .data(tree.descendants())
            .enter()
            .append('g')
            .attr('class', 'node')
            .attr('transform', d => `translate(${d.x},${d.y})`);
            
        nodeGroups.append('circle')
            .attr('r', this.nodeSize / 2)
            .attr('fill', d => this.getNodeColor(d.data.symbol))
            .attr('stroke', '#ffffff')
            .attr('stroke-width', 2)
            .style('opacity', 0)
            .transition()
            .duration(200)
            .style('opacity', 1);
            
        nodeGroups.append('text')
            .attr('dy', '0.35em')
            .attr('text-anchor', 'middle')
            .attr('fill', '#ffffff')
            .attr('font-size', '12px')
            .attr('font-weight', 'bold')
            .text(d => d.data.symbol === 'epsilon' ? 'ε' : d.data.symbol)
            .style('opacity', 0)
            .transition()
            .duration(200)
            .style('opacity', 1);
    }

    buildTreeHierarchy(nodes) {
        if (nodes.length === 0) return null;
        
        const nodeMap = new Map();
        nodes.forEach(node => {
            nodeMap.set(node.id, { 
                id: node.id,
                symbol: node.symbol, 
                children: [] 
            });
        });

        let root = null;
        nodes.forEach(node => {
            const treeNode = nodeMap.get(node.id);
            if (node.parent && nodeMap.has(node.parent)) {
                const parent = nodeMap.get(node.parent);
                parent.children.push(treeNode);
            } else if (!node.parent) {
                root = treeNode;
            }
        });

        return root;
    }

    renderStaticTree(treeData) {
        console.log('Rendering static tree:', treeData);
        this.renderTree(treeData, false);
    }

    calculateOptimalLayout(treeData) {
        const nodeCount = this.countNodes(treeData);
        const depth = this.getTreeDepth(treeData);
        
        // Adjust node size based on tree complexity
        if (nodeCount > 20) {
            this.nodeSize = Math.max(25, 60 - nodeCount);
        } else if (nodeCount > 10) {
            this.nodeSize = Math.max(30, 50 - nodeCount);
        }
        
        // Adjust container size for large trees
        if (nodeCount > 15 || depth > 4) {
            this.width = Math.max(this.width, nodeCount * 60);
            this.height = Math.max(this.height, depth * 100);
            this.svg.attr('width', this.width).attr('height', this.height);
        }
    }

    countNodes(node) {
        if (!node) return 0;
        let count = 1;
        if (node.children) {
            node.children.forEach(child => count += this.countNodes(child));
        }
        return count;
    }

    getTreeDepth(node) {
        if (!node || !node.children || node.children.length === 0) return 1;
        return 1 + Math.max(...node.children.map(child => this.getTreeDepth(child)));
    }

    renderTree(treeData, animated = false) {
        try {
            const hierarchy = d3.hierarchy(treeData);
            const nodeCount = hierarchy.descendants().length;
            const depth = hierarchy.height;
            
            // Dynamic spacing based on tree size
            const nodeSpacing = Math.max(40, 120 - nodeCount * 2);
            const levelSpacing = Math.max(60, 100 - depth * 5);
            
            const treeLayout = d3.tree()
                .size([this.width - 100, this.height - 100])
                .separation((a, b) => {
                    return a.parent === b.parent ? nodeSpacing / 50 : nodeSpacing / 30;
                });
            
            const tree = treeLayout(hierarchy);

            // Clear previous content
            this.treeGroup.selectAll('*').remove();

            // Center the tree
            const g = this.treeGroup.attr('transform', `translate(50, 50)`);

            // Render links
            if (tree.links().length > 0) {
                const links = g.selectAll('.link')
                    .data(tree.links())
                    .enter()
                    .append('path')
                    .attr('class', 'link')
                    .attr('fill', 'none')
                    .attr('stroke', '#94a3b8')
                    .attr('stroke-width', Math.max(1, 3 - nodeCount / 10))
                    .attr('d', d3.linkVertical()
                        .x(d => d.x)
                        .y(d => d.y))
                    .style('opacity', animated ? 0 : 1);

                if (animated) {
                    links.transition()
                        .duration(300)
                        .style('opacity', 1);
                }
            }

            // Render nodes
            const nodeGroups = g.selectAll('.node')
                .data(tree.descendants())
                .enter()
                .append('g')
                .attr('class', 'node')
                .attr('transform', d => `translate(${d.x},${d.y})`);

            // Add circles with dynamic sizing
            const radius = Math.max(15, this.nodeSize / 2);
            const fontSize = Math.max(10, 14 - nodeCount / 8);
            
            nodeGroups.append('circle')
                .attr('r', radius)
                .attr('fill', d => this.getNodeColor(d.data.symbol))
                .attr('stroke', '#ffffff')
                .attr('stroke-width', Math.max(1, 3 - nodeCount / 15))
                .style('opacity', animated ? 0 : 1)
                .style('filter', 'drop-shadow(0 2px 4px rgba(0,0,0,0.2))');

            // Add text with dynamic sizing
            nodeGroups.append('text')
                .attr('dy', '0.35em')
                .attr('text-anchor', 'middle')
                .attr('fill', '#ffffff')
                .attr('font-size', `${fontSize}px`)
                .attr('font-weight', 'bold')
                .text(d => d.data.symbol === 'epsilon' ? 'ε' : d.data.symbol)
                .style('opacity', animated ? 0 : 1);

            if (animated) {
                nodeGroups.selectAll('circle, text')
                    .transition()
                    .duration(300)
                    .style('opacity', 1);
            }

        } catch (error) {
            console.error('Error rendering tree:', error);
            this.showError('Failed to render parse tree');
        }
    }

    getNodeColor(symbol) {
        const colors = {
            'E': '#6366f1',
            "E'": '#8b5cf6',
            'T': '#10b981',
            "T'": '#06d6a0',
            'F': '#f59e0b',
            'id': '#ef4444',
            '+': '#3b82f6',
            '*': '#8b5cf6',
            '(': '#6b7280',
            ')': '#6b7280',
            'ε': '#9ca3af'
        };
        return colors[symbol] || '#6b7280';
    }

    showPlaceholder() {
        this.container.selectAll('*').remove();
        this.container.append('div')
            .attr('class', 'placeholder')
            .html(`
                <i class="fas fa-tree"></i>
                <p>Enter an expression and click Parse to see the visualization</p>
            `);
    }

    showError(message) {
        this.container.selectAll('*').remove();
        this.container.append('div')
            .attr('class', 'placeholder')
            .style('color', '#ef4444')
            .html(`
                <i class="fas fa-exclamation-triangle"></i>
                <p>${message}</p>
            `);
    }
}

// Global visualizer instance
let visualizer = null;