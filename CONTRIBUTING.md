# Contributing to tai

Thank you for your interest in contributing to tai! This document provides guidelines and instructions for contributing.

## Getting Started

### Prerequisites

- Python 3.9 or higher
- Git

### Setup Development Environment

1. **Fork and clone the repository**

   ```bash
   git clone https://github.com/jasonwu001t/tai.git
   cd tai
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install development dependencies**

   ```bash
   pip install -e ".[dev]"
   ```

4. **Install pre-commit hooks**

   ```bash
   pre-commit install
   ```

## Development Workflow

### Code Style

We use the following tools to maintain code quality:

- **Black** for code formatting
- **isort** for import sorting
- **flake8** for linting
- **mypy** for type checking

Run all checks:

```bash
# Format code
black tai/
isort tai/

# Lint
flake8 tai/

# Type check
mypy tai/
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=tai --cov-report=html

# Run specific test file
pytest tests/test_atom.py
```

### Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Examples:
```
feat(broker): add TD Ameritrade integration
fix(atom): handle empty response from FRED API
docs(readme): update installation instructions
```

## Adding New Providers

### Adding a New Trading Broker

1. Create a new folder: `tai/broker/newbroker/`

2. Create required files:

   ```
   tai/broker/newbroker/
   ├── __init__.py
   ├── auth.py
   └── broker.py
   ```

3. Implement the `TradingBroker` interface:

   ```python
   # broker.py
   from tai.broker.abc import TradingBroker
   
   class NewBroker(TradingBroker):
       @property
       def name(self) -> str:
           return 'newbroker'
       
       def is_authenticated(self) -> bool:
           # Implementation
           pass
       
       def get_historical(self, symbol, start, end, timeframe='1D'):
           # Implementation
           pass
       
       # ... implement all required methods
   ```

4. Export in `tai/broker/__init__.py`:

   ```python
   elif name == "NewBroker":
       from tai.broker.newbroker import NewBroker
       return NewBroker
   ```

5. Register in `tai/atom/__init__.py` and `tai/trade/__init__.py`

6. Add tests in `tests/test_newbroker.py`

7. Update documentation

### Adding a New Data Provider

Follow similar steps, implementing the appropriate interface:
- `EconomicProvider` for economic data
- `FundamentalProvider` for fundamental data
- `SocialProvider` for social data

## Pull Request Process

1. **Create a feature branch**

   ```bash
   git checkout -b feat/your-feature-name
   ```

2. **Make your changes**
   - Write clean, documented code
   - Add tests for new functionality
   - Update documentation as needed

3. **Run all checks**

   ```bash
   black tai/
   isort tai/
   flake8 tai/
   mypy tai/
   pytest
   ```

4. **Commit your changes**

   ```bash
   git add .
   git commit -m "feat(scope): description"
   ```

5. **Push and create PR**

   ```bash
   git push origin feat/your-feature-name
   ```

6. **PR Requirements**
   - Clear description of changes
   - All tests passing
   - Code review approval
   - No merge conflicts

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow

## Questions?

Feel free to open an issue for any questions or suggestions!
