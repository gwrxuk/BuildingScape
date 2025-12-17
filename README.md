# BuildingScape AI - Urban Landscape Optimization Platform

An intelligent platform for urban landscape planning and design using generative AI, spatial analysis, and multi-objective optimization.

## 🎯 Project Overview

This project demonstrates cutting-edge design technology for automating urban landscape design processes. It combines:

- **Generative AI Models**: Neural networks for generating optimal urban landscape configurations
- **Spatial Analysis**: GIS-based analysis for environmental and accessibility assessments
- **Multi-objective Optimization**: Balancing green space, accessibility, environmental performance, and aesthetics
- **Interactive Visualization**: Real-time 3D visualization and performance dashboards

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React/Leaflet)                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   Map    │  │  Design  │  │ Analysis │  │Dashboard │   │
│  │  Viewer  │  │  Studio  │  │  Panel   │  │  View    │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Gen AI   │  │ Spatial  │  │Optimizer │  │  Data    │   │
│  │ Engine   │  │ Analysis │  │  Engine  │  │ Manager  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Features

### 1. Generative Design Engine
- Variational Autoencoder (VAE) for landscape pattern generation
- GAN-based terrain and vegetation synthesis
- Reinforcement learning for iterative design improvement

### 2. Spatial Analysis Module
- Land use classification and analysis
- Green space connectivity assessment
- Accessibility mapping (walkability, transit access)
- Microclimate simulation
- Biodiversity corridor analysis

### 3. Multi-objective Optimization
- Pareto-optimal solution discovery
- Constraint-based optimization
- Trade-off visualization
- Sensitivity analysis

### 4. Performance Assessment
- Environmental metrics (carbon sequestration, heat island effect)
- Social metrics (accessibility, equity)
- Economic metrics (land value, maintenance cost)
- Aesthetic metrics (visual quality, spatial harmony)

## 📦 Installation

### Prerequisites
- Python 3.10+
- Node.js 18+ (for frontend development)
- GDAL/OGR for geospatial operations

### Backend Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## 📊 Sample Data

The project includes sample datasets for Singapore urban landscapes:
- Land use data (GeoJSON)
- Green space inventory
- Population density grids
- Transportation networks
- Environmental sensor data

## 🔬 Research Applications

This platform supports research in:
- Urban green infrastructure planning
- Climate-adaptive landscape design
- Equitable green space distribution
- Nature-based solutions optimization
- Urban biodiversity enhancement

## 📝 Publications & Citations

If you use this platform in your research, please cite:

```bibtex
@software{buildingscape_ai,
  title = {BuildingScape AI: Urban Landscape Optimization Platform},
  year = {2025},
  url = {https://github.com/buildingscape-ai}
}
```

## 🤝 Contributing

We welcome contributions from researchers and practitioners. See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

