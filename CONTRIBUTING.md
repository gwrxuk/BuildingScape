# Contributing to BuildingScape AI

Thank you for your interest in contributing to BuildingScape AI! This document provides guidelines for contributing to this urban landscape optimization platform.

## 🎯 Project Goals

BuildingScape AI aims to:
- Automate urban landscape design using generative AI
- Provide spatial analysis tools for performance assessment
- Enable multi-objective optimization for sustainable design
- Support evidence-based decision making in urban planning

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Git
- Understanding of GIS concepts
- Familiarity with machine learning (helpful but not required)

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/buildingscape-ai.git
   cd buildingscape-ai
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Run tests**
   ```bash
   pytest tests/
   ```

5. **Start development server**
   ```bash
   uvicorn app.main:app --reload
   ```

## 📁 Project Structure

```
buildingscape-ai/
├── app/                    # Main application
│   ├── main.py            # FastAPI application
│   ├── routers/           # API endpoints
│   ├── models/            # AI/ML models
│   └── spatial/           # Spatial analysis
├── frontend/              # Web interface
├── data/                  # Sample datasets
├── notebooks/             # Jupyter notebooks
├── tests/                 # Test suite
└── docs/                  # Documentation
```

## 🔧 Development Guidelines

### Code Style

- Follow PEP 8 for Python code
- Use type hints for function signatures
- Write docstrings for all public functions
- Keep functions focused and under 50 lines

### Git Workflow

1. Create a feature branch from `main`
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes with clear commit messages
   ```bash
   git commit -m "feat: add green space connectivity analysis"
   ```

3. Push and create a pull request
   ```bash
   git push origin feature/your-feature-name
   ```

### Commit Message Format

Use conventional commits:
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_spatial.py
```

### Writing Tests

- Place tests in the `tests/` directory
- Name test files with `test_` prefix
- Use fixtures for common setup
- Aim for >80% code coverage

## 📊 Areas for Contribution

### High Priority

- [ ] Improve VAE model architecture for better generation quality
- [ ] Add support for more GIS data formats
- [ ] Implement real-time collaborative editing
- [ ] Add accessibility analysis features

### Medium Priority

- [ ] Create additional visualization dashboards
- [ ] Improve optimization algorithm performance
- [ ] Add export functionality (CAD, GIS formats)
- [ ] Implement user authentication

### Low Priority

- [ ] Add internationalization support
- [ ] Create mobile-responsive design
- [ ] Add dark/light theme toggle

## 📝 Documentation

- Update documentation for any API changes
- Add examples for new features
- Keep README.md up to date
- Document complex algorithms

## 🤝 Code Review Process

1. All changes require pull request review
2. At least one approval needed to merge
3. All tests must pass
4. Code coverage should not decrease
5. No linting errors

## 📬 Communication

- **Issues**: Use GitHub Issues for bugs and features
- **Discussions**: Use GitHub Discussions for questions
- **Email**: research@buildingscape-ai.org for collaboration

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for helping make urban landscapes greener and more sustainable! 🌿

