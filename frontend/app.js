/**
 * BuildingScape AI - Frontend Application
 * Urban Landscape Optimization Platform
 */

// ===================================
// Configuration
// ===================================

const API_BASE = '/api';
const DEFAULT_COORDS = [1.3521, 103.8198]; // Singapore
const DEFAULT_ZOOM = 12;

// ===================================
// State Management
// ===================================

const state = {
    currentView: 'dashboard',
    map: null,
    charts: {},
    generatedDesigns: [],
    analysisResults: null,
    optimizationResults: null
};

// ===================================
// Initialization
// ===================================

document.addEventListener('DOMContentLoaded', () => {
    initializeNavigation();
    initializeMap();
    initializeCharts();
    initializeFormHandlers();
    initializeSliders();
    
    // Load initial data
    loadDashboardData();
});

// ===================================
// Navigation
// ===================================

function initializeNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const view = link.dataset.view;
            switchView(view);
            
            // Update active state
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
        });
    });

    // API docs button
    document.getElementById('api-docs-btn')?.addEventListener('click', () => {
        window.open('/api/docs', '_blank');
    });
}

function switchView(viewName) {
    const views = document.querySelectorAll('.view');
    views.forEach(view => view.classList.remove('active'));
    
    const targetView = document.getElementById(`${viewName}-view`);
    if (targetView) {
        targetView.classList.add('active');
        state.currentView = viewName;
        
        // Refresh view-specific content
        if (viewName === 'dashboard' && state.map) {
            state.map.invalidateSize();
        }
    }
}

// ===================================
// Map Initialization
// ===================================

function initializeMap() {
    // Initialize Leaflet map
    state.map = L.map('map', {
        center: DEFAULT_COORDS,
        zoom: DEFAULT_ZOOM,
        zoomControl: true
    });

    // Add tile layer
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
        maxZoom: 19
    }).addTo(state.map);

    // Add sample markers for green spaces
    addSampleGreenSpaces();

    // Layer selector
    document.getElementById('layer-select')?.addEventListener('change', (e) => {
        changeMapLayer(e.target.value);
    });
}

function addSampleGreenSpaces() {
    const greenSpaces = [
        { name: 'Gardens by the Bay', coords: [1.2816, 103.8636], size: 'large' },
        { name: 'Botanic Gardens', coords: [1.3138, 103.8159], size: 'large' },
        { name: 'East Coast Park', coords: [1.3008, 103.9123], size: 'large' },
        { name: 'Bishan-AMK Park', coords: [1.3614, 103.8454], size: 'medium' },
        { name: 'Fort Canning Park', coords: [1.2948, 103.8461], size: 'medium' },
        { name: 'Labrador Nature Reserve', coords: [1.2644, 103.8024], size: 'medium' }
    ];

    const greenIcon = L.divIcon({
        className: 'green-marker',
        html: `<div style="
            width: 24px;
            height: 24px;
            background: linear-gradient(135deg, #10b981, #059669);
            border: 2px solid white;
            border-radius: 50%;
            box-shadow: 0 2px 8px rgba(0,0,0,0.3);
        "></div>`,
        iconSize: [24, 24],
        iconAnchor: [12, 12]
    });

    greenSpaces.forEach(space => {
        L.marker(space.coords, { icon: greenIcon })
            .addTo(state.map)
            .bindPopup(`
                <div style="font-family: 'Outfit', sans-serif;">
                    <strong>${space.name}</strong><br>
                    <span style="color: #10b981;">●</span> Green Space (${space.size})
                </div>
            `);
    });

    // Add a circle to show coverage area
    L.circle(DEFAULT_COORDS, {
        radius: 8000,
        color: '#10b981',
        fillColor: '#10b981',
        fillOpacity: 0.1,
        weight: 1
    }).addTo(state.map);
}

function changeMapLayer(layerType) {
    // Remove existing tile layers
    state.map.eachLayer(layer => {
        if (layer instanceof L.TileLayer) {
            state.map.removeLayer(layer);
        }
    });

    const layers = {
        satellite: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        terrain: 'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
        'green-space': 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
        'heat-map': 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
    };

    L.tileLayer(layers[layerType] || layers['green-space'], {
        maxZoom: 19
    }).addTo(state.map);
}

// ===================================
// Charts
// ===================================

function initializeCharts() {
    const ctx = document.getElementById('performance-chart')?.getContext('2d');
    if (!ctx) return;

    state.charts.performance = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Green Coverage', 'Biodiversity', 'Accessibility', 'Environmental', 'Social Equity'],
            datasets: [{
                label: 'Current Performance',
                data: [72, 68, 78, 65, 71],
                backgroundColor: 'rgba(16, 185, 129, 0.2)',
                borderColor: '#10b981',
                borderWidth: 2,
                pointBackgroundColor: '#10b981',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: '#10b981'
            }, {
                label: 'Target',
                data: [85, 80, 90, 80, 85],
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderColor: '#3b82f6',
                borderWidth: 1,
                borderDash: [5, 5],
                pointBackgroundColor: '#3b82f6',
                pointBorderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        stepSize: 20,
                        color: '#64748b',
                        backdropColor: 'transparent'
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    },
                    angleLines: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    },
                    pointLabels: {
                        color: '#94a3b8',
                        font: {
                            family: "'Outfit', sans-serif",
                            size: 11
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#94a3b8',
                        font: {
                            family: "'Outfit', sans-serif"
                        },
                        padding: 20
                    }
                }
            }
        }
    });

    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            updateChartType(btn.dataset.chart);
        });
    });
}

function updateChartType(type) {
    if (!state.charts.performance) return;

    const chartData = {
        radar: {
            type: 'radar',
            data: {
                labels: ['Green Coverage', 'Biodiversity', 'Accessibility', 'Environmental', 'Social Equity'],
                datasets: [{
                    label: 'Current Performance',
                    data: [72, 68, 78, 65, 71],
                    backgroundColor: 'rgba(16, 185, 129, 0.2)',
                    borderColor: '#10b981',
                    borderWidth: 2
                }]
            }
        },
        bar: {
            type: 'bar',
            data: {
                labels: ['Green Coverage', 'Biodiversity', 'Accessibility', 'Environmental', 'Social Equity'],
                datasets: [{
                    label: 'Score',
                    data: [72, 68, 78, 65, 71],
                    backgroundColor: [
                        'rgba(16, 185, 129, 0.8)',
                        'rgba(59, 130, 246, 0.8)',
                        'rgba(245, 158, 11, 0.8)',
                        'rgba(168, 85, 247, 0.8)',
                        'rgba(244, 63, 94, 0.8)'
                    ],
                    borderRadius: 6
                }]
            }
        },
        line: {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                    label: 'Overall Score',
                    data: [65, 68, 70, 72, 74, 75],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true,
                    tension: 0.4
                }]
            }
        }
    };

    state.charts.performance.destroy();
    
    const ctx = document.getElementById('performance-chart').getContext('2d');
    state.charts.performance = new Chart(ctx, {
        type: chartData[type].type,
        data: chartData[type].data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: type !== 'bar',
                    position: 'bottom',
                    labels: { color: '#94a3b8' }
                }
            },
            scales: type === 'radar' ? {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { color: '#64748b', backdropColor: 'transparent' },
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    angleLines: { color: 'rgba(148, 163, 184, 0.1)' },
                    pointLabels: { color: '#94a3b8' }
                }
            } : {
                x: {
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: { color: '#94a3b8' }
                },
                y: {
                    beginAtZero: true,
                    max: 100,
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}

// ===================================
// Form Handlers
// ===================================

function initializeFormHandlers() {
    // Generate button
    document.getElementById('generate-btn')?.addEventListener('click', handleGenerate);
    
    // Analyze button
    document.getElementById('analyze-btn')?.addEventListener('click', handleAnalyze);
    
    // Optimize button
    document.getElementById('optimize-btn')?.addEventListener('click', handleOptimize);
}

async function handleGenerate() {
    showLoading('Generating landscape designs...');
    
    const config = {
        style: document.getElementById('design-style').value,
        green_coverage_target: parseInt(document.getElementById('green-coverage-slider').value) / 100,
        tree_density: parseInt(document.getElementById('tree-density-slider').value) / 100,
        water_features: document.getElementById('water-features').checked,
        biodiversity_priority: parseInt(document.getElementById('biodiversity-slider').value) / 100,
        climate_adaptation: document.getElementById('climate-adaptation').checked
    };
    
    const numVariants = parseInt(document.getElementById('num-variants').value);
    
    try {
        const response = await fetch(`${API_BASE}/generation/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                region_bounds: { min_x: 103.6, min_y: 1.2, max_x: 104.0, max_y: 1.47 },
                config: config,
                num_variants: numVariants
            })
        });
        
        const data = await response.json();
        state.generatedDesigns = data.generated_designs;
        renderGeneratedDesigns();
        showToast('Designs generated successfully!', 'success');
    } catch (error) {
        console.error('Generation error:', error);
        // Generate mock data for demo
        state.generatedDesigns = generateMockDesigns(numVariants, config);
        renderGeneratedDesigns();
        showToast('Designs generated (demo mode)', 'success');
    }
    
    hideLoading();
}

function generateMockDesigns(count, config) {
    const designs = [];
    for (let i = 0; i < count; i++) {
        designs.push({
            design_id: `GEN-${Date.now()}-${i.toString().padStart(3, '0')}`,
            style: config.style,
            metrics: {
                green_coverage: config.green_coverage_target + (Math.random() - 0.5) * 0.1,
                biodiversity_index: 0.5 + Math.random() * 0.4,
                accessibility_score: 60 + Math.random() * 35,
                aesthetic_score: 65 + Math.random() * 30,
                environmental_performance: 55 + Math.random() * 40
            },
            elements: generateMockElements()
        });
    }
    return designs;
}

function generateMockElements() {
    const elements = [];
    const count = 20 + Math.floor(Math.random() * 30);
    
    for (let i = 0; i < count; i++) {
        elements.push({
            type: ['tree', 'green_patch', 'pathway', 'water_feature'][Math.floor(Math.random() * 4)],
            x: Math.random() * 100,
            y: Math.random() * 100
        });
    }
    
    return elements;
}

function renderGeneratedDesigns() {
    const grid = document.getElementById('designs-grid');
    const actions = document.getElementById('design-actions');
    
    if (state.generatedDesigns.length === 0) {
        grid.innerHTML = `
            <div class="design-placeholder">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <rect x="3" y="3" width="18" height="18" rx="2"/>
                    <circle cx="8.5" cy="8.5" r="1.5"/>
                    <polyline points="21,15 16,10 5,21"/>
                </svg>
                <p>Configure parameters and click "Generate Designs" to create new landscape designs</p>
            </div>
        `;
        actions.style.display = 'none';
        return;
    }
    
    actions.style.display = 'flex';
    grid.innerHTML = state.generatedDesigns.map((design, index) => `
        <div class="design-card" data-index="${index}">
            <div class="design-preview">
                <canvas id="design-canvas-${index}"></canvas>
            </div>
            <div class="design-info">
                <div class="design-title">${design.design_id}</div>
                <div class="design-metrics">
                    <span class="metric-tag">🌿 ${(design.metrics.green_coverage * 100).toFixed(0)}%</span>
                    <span class="metric-tag">🦋 ${design.metrics.biodiversity_index.toFixed(2)}</span>
                    <span class="metric-tag">♿ ${design.metrics.accessibility_score.toFixed(0)}</span>
                </div>
            </div>
        </div>
    `).join('');
    
    // Render preview canvases
    state.generatedDesigns.forEach((design, index) => {
        renderDesignPreview(design, index);
    });
}

function renderDesignPreview(design, index) {
    const canvas = document.getElementById(`design-canvas-${index}`);
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const rect = canvas.parentElement.getBoundingClientRect();
    canvas.width = rect.width;
    canvas.height = rect.height;
    
    // Background
    ctx.fillStyle = '#1e293b';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw elements
    design.elements.forEach(element => {
        const x = (element.x / 100) * canvas.width;
        const y = (element.y / 100) * canvas.height;
        
        switch (element.type) {
            case 'tree':
                ctx.fillStyle = '#10b981';
                ctx.beginPath();
                ctx.arc(x, y, 6, 0, Math.PI * 2);
                ctx.fill();
                break;
            case 'green_patch':
                ctx.fillStyle = 'rgba(16, 185, 129, 0.3)';
                ctx.fillRect(x - 15, y - 15, 30, 30);
                break;
            case 'pathway':
                ctx.strokeStyle = '#64748b';
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.moveTo(x, y);
                ctx.lineTo(x + 30, y + 20);
                ctx.stroke();
                break;
            case 'water_feature':
                ctx.fillStyle = 'rgba(59, 130, 246, 0.5)';
                ctx.beginPath();
                ctx.arc(x, y, 10, 0, Math.PI * 2);
                ctx.fill();
                break;
        }
    });
}

async function handleAnalyze() {
    showLoading('Running spatial analysis...');
    
    const analysisType = document.getElementById('analysis-type').value;
    const regionId = document.getElementById('region-id').value;
    
    try {
        const response = await fetch(`${API_BASE}/analysis/comprehensive`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                region_id: regionId,
                analysis_type: analysisType
            })
        });
        
        const data = await response.json();
        state.analysisResults = data;
        renderAnalysisResults();
        showToast('Analysis completed!', 'success');
    } catch (error) {
        console.error('Analysis error:', error);
        // Generate mock results
        state.analysisResults = generateMockAnalysis(regionId);
        renderAnalysisResults();
        showToast('Analysis completed (demo mode)', 'success');
    }
    
    hideLoading();
}

function generateMockAnalysis(regionId) {
    return {
        region_id: regionId,
        green_space: {
            total_area_sqm: 85000 + Math.random() * 50000,
            coverage_percentage: 25 + Math.random() * 20,
            per_capita_sqm: 8 + Math.random() * 10,
            connectivity_index: 0.4 + Math.random() * 0.4,
            biodiversity_score: 0.5 + Math.random() * 0.4
        },
        accessibility: {
            walkability_score: 65 + Math.random() * 30,
            green_space_access_300m: 60 + Math.random() * 30,
            equity_index: 0.5 + Math.random() * 0.4
        },
        environmental: {
            carbon_sequestration_tons: 200 + Math.random() * 600,
            heat_island_reduction: 1.5 + Math.random() * 3,
            stormwater_retention_m3: 8000 + Math.random() * 15000
        },
        overall_score: 65 + Math.random() * 25,
        recommendations: [
            'Increase green corridor connectivity in eastern sector',
            'Add pocket parks in high-density residential areas',
            'Implement green roofs on commercial buildings',
            'Enhance tree canopy coverage along main streets'
        ]
    };
}

function renderAnalysisResults() {
    const container = document.getElementById('analysis-results');
    const results = state.analysisResults;
    
    if (!results) {
        container.innerHTML = `
            <div class="results-placeholder">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <path d="M21 21l-6-6m2-5a7 7 0 1 1-14 0 7 7 0 0 1 14 0z"/>
                </svg>
                <p>Select analysis type and click "Run Analysis" to see results</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = `
        <div class="results-grid">
            <div class="result-card">
                <div class="result-label">Green Coverage</div>
                <div class="result-value">${results.green_space.coverage_percentage.toFixed(1)}<span class="result-unit">%</span></div>
            </div>
            <div class="result-card">
                <div class="result-label">Per Capita Green Space</div>
                <div class="result-value">${results.green_space.per_capita_sqm.toFixed(1)}<span class="result-unit">m²</span></div>
            </div>
            <div class="result-card">
                <div class="result-label">Accessibility (300m)</div>
                <div class="result-value">${results.accessibility.green_space_access_300m.toFixed(0)}<span class="result-unit">%</span></div>
            </div>
            <div class="result-card">
                <div class="result-label">Connectivity Index</div>
                <div class="result-value">${results.green_space.connectivity_index.toFixed(2)}</div>
            </div>
            <div class="result-card">
                <div class="result-label">Biodiversity Score</div>
                <div class="result-value">${results.green_space.biodiversity_score.toFixed(2)}</div>
            </div>
            <div class="result-card">
                <div class="result-label">Carbon Sequestration</div>
                <div class="result-value">${results.environmental.carbon_sequestration_tons.toFixed(0)}<span class="result-unit">t/yr</span></div>
            </div>
            <div class="result-card">
                <div class="result-label">Heat Island Reduction</div>
                <div class="result-value">${results.environmental.heat_island_reduction.toFixed(1)}<span class="result-unit">°C</span></div>
            </div>
            <div class="result-card">
                <div class="result-label">Overall Score</div>
                <div class="result-value">${results.overall_score.toFixed(0)}</div>
            </div>
        </div>
        <div class="recommendations-list">
            <h3>Recommendations</h3>
            ${results.recommendations.map(rec => `
                <div class="recommendation-item">${rec}</div>
            `).join('')}
        </div>
    `;
}

async function handleOptimize() {
    showLoading('Running multi-objective optimization...');
    
    const algorithm = document.getElementById('opt-algorithm').value;
    const populationSize = parseInt(document.getElementById('population-size').value);
    const generations = parseInt(document.getElementById('generations').value);
    
    try {
        const response = await fetch(`${API_BASE}/optimization/optimize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                initial_design: {},
                objectives: {
                    green_coverage: parseInt(document.getElementById('weight-green')?.value || 25) / 100,
                    biodiversity: parseInt(document.getElementById('weight-biodiversity')?.value || 20) / 100,
                    accessibility: parseInt(document.getElementById('weight-accessibility')?.value || 20) / 100,
                    environmental_performance: parseInt(document.getElementById('weight-environmental')?.value || 20) / 100,
                    cost_efficiency: parseInt(document.getElementById('weight-cost')?.value || 15) / 100
                },
                population_size: populationSize,
                generations: generations
            })
        });
        
        const data = await response.json();
        state.optimizationResults = data;
        renderOptimizationResults();
        showToast('Optimization completed!', 'success');
    } catch (error) {
        console.error('Optimization error:', error);
        // Generate mock results
        state.optimizationResults = generateMockOptimization();
        renderOptimizationResults();
        showToast('Optimization completed (demo mode)', 'success');
    }
    
    hideLoading();
}

function generateMockOptimization() {
    const solutions = [];
    const count = 8;
    
    for (let i = 0; i < count; i++) {
        const t = i / (count - 1);
        solutions.push({
            solution_id: `OPT-${i.toString().padStart(3, '0')}`,
            objectives: {
                green_coverage: 0.2 + t * 0.3,
                biodiversity: 0.3 + t * 0.45,
                accessibility: 0.9 - t * 0.25,
                environmental_performance: 0.4 + t * 0.4,
                cost_efficiency: 0.85 - t * 0.35
            },
            rank: 1
        });
    }
    
    return {
        status: 'completed',
        pareto_front: solutions,
        statistics: {
            pareto_solutions_found: count,
            hypervolume_indicator: 0.82 + Math.random() * 0.1
        },
        recommended_solution: solutions[Math.floor(count / 2)]
    };
}

function renderOptimizationResults() {
    const container = document.getElementById('pareto-container');
    const results = state.optimizationResults;
    
    if (!results) {
        container.innerHTML = `
            <div class="pareto-placeholder">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <path d="M3 3v18h18"/>
                    <path d="M18.7 8l-5.1 5.2-2.8-2.7L7 14.3"/>
                </svg>
                <p>Configure optimization parameters and run to explore the Pareto front</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = `
        <canvas id="pareto-chart" class="pareto-chart"></canvas>
        <div class="pareto-solutions">
            ${results.pareto_front.map((sol, idx) => `
                <div class="solution-card ${idx === Math.floor(results.pareto_front.length / 2) ? 'selected' : ''}" data-index="${idx}">
                    <div class="solution-id">${sol.solution_id}</div>
                    <div class="solution-metrics">
                        <div class="solution-metric">
                            <span class="solution-metric-label">Green</span>
                            <span class="solution-metric-value">${(sol.objectives.green_coverage * 100).toFixed(0)}%</span>
                        </div>
                        <div class="solution-metric">
                            <span class="solution-metric-label">Access</span>
                            <span class="solution-metric-value">${(sol.objectives.accessibility * 100).toFixed(0)}%</span>
                        </div>
                        <div class="solution-metric">
                            <span class="solution-metric-label">Cost Eff</span>
                            <span class="solution-metric-value">${(sol.objectives.cost_efficiency * 100).toFixed(0)}%</span>
                        </div>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
    
    // Render Pareto chart
    renderParetoChart(results.pareto_front);
    
    // Add click handlers for solution cards
    document.querySelectorAll('.solution-card').forEach(card => {
        card.addEventListener('click', () => {
            document.querySelectorAll('.solution-card').forEach(c => c.classList.remove('selected'));
            card.classList.add('selected');
        });
    });
}

function renderParetoChart(solutions) {
    const ctx = document.getElementById('pareto-chart')?.getContext('2d');
    if (!ctx) return;
    
    const data = solutions.map(sol => ({
        x: sol.objectives.green_coverage * 100,
        y: sol.objectives.cost_efficiency * 100
    }));
    
    new Chart(ctx, {
        type: 'scatter',
        data: {
            datasets: [{
                label: 'Pareto Solutions',
                data: data,
                backgroundColor: '#10b981',
                borderColor: '#10b981',
                pointRadius: 8,
                pointHoverRadius: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Green Coverage (%)',
                        color: '#94a3b8'
                    },
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: { color: '#94a3b8' }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Cost Efficiency (%)',
                        color: '#94a3b8'
                    },
                    grid: { color: 'rgba(148, 163, 184, 0.1)' },
                    ticks: { color: '#94a3b8' }
                }
            },
            plugins: {
                legend: {
                    labels: { color: '#94a3b8' }
                },
                tooltip: {
                    callbacks: {
                        label: (context) => {
                            const sol = solutions[context.dataIndex];
                            return [
                                `Green: ${(sol.objectives.green_coverage * 100).toFixed(1)}%`,
                                `Cost Eff: ${(sol.objectives.cost_efficiency * 100).toFixed(1)}%`,
                                `Biodiversity: ${sol.objectives.biodiversity.toFixed(2)}`
                            ];
                        }
                    }
                }
            }
        }
    });
}

// ===================================
// Sliders
// ===================================

function initializeSliders() {
    const sliders = document.querySelectorAll('input[type="range"]');
    
    sliders.forEach(slider => {
        const valueSpan = slider.parentElement.querySelector('.slider-value');
        
        slider.addEventListener('input', () => {
            if (valueSpan) {
                valueSpan.textContent = slider.value + '%';
            }
        });
    });
}

// ===================================
// Dashboard Data
// ===================================

async function loadDashboardData() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        console.log('API Health:', data);
    } catch (error) {
        console.log('Running in demo mode - API not available');
    }
    
    // Update stats with mock data
    updateDashboardStats({
        greenCoverage: 32.5,
        accessibility: 78,
        biodiversity: 0.72,
        optimizationScore: 85
    });
}

function updateDashboardStats(stats) {
    const elements = {
        'green-coverage': `${stats.greenCoverage}%`,
        'accessibility-score': `${stats.accessibility}%`,
        'biodiversity-index': stats.biodiversity.toFixed(2),
        'optimization-score': stats.optimizationScore
    };
    
    Object.entries(elements).forEach(([id, value]) => {
        const el = document.getElementById(id);
        if (el) el.textContent = value;
    });
}

// ===================================
// Utilities
// ===================================

function showLoading(message = 'Processing...') {
    const overlay = document.getElementById('loading-overlay');
    const text = overlay?.querySelector('.loading-text');
    
    if (text) text.textContent = message;
    if (overlay) overlay.classList.add('active');
}

function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.classList.remove('active');
}

function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span class="toast-message">${message}</span>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100px)';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

