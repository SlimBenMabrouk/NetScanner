# Contributing to NetScanner

Thank you for your interest in contributing to NetScanner! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors.

### Our Standards

- Be respectful and inclusive
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy towards others

### Unacceptable Behavior

- Harassment or discrimination
- Trolling or insulting comments
- Publishing others' private information
- Other unprofessional conduct

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/netscanner.git`
3. Add upstream remote: `git remote add upstream https://github.com/original/netscanner.git`
4. Create a branch: `git checkout -b feature/your-feature-name`

## Development Setup

### Prerequisites

- Python 3.9+
- Node.js 16+ (for frontend)
- Git
- Docker (optional)

### Setup Steps

```bash
# Clone repository
git clone https://github.com/yourusername/netscanner.git
cd netscanner

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Install pre-commit hooks
pre-commit install

# Run tests
pytest tests/
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

## How to Contribute

### Types of Contributions

1. **Bug Fixes**: Fix existing issues
2. **New Features**: Add new functionality
3. **Documentation**: Improve docs
4. **Tests**: Add or improve tests
5. **Scripts**: Create new scanning scripts
6. **Performance**: Optimize code

### Contribution Workflow

1. **Find or Create an Issue**
   - Check existing issues
   - Create new issue if needed
   - Discuss approach before coding

2. **Fork and Branch**
   ```bash
   git checkout -b feature/your-feature
   ```

3. **Make Changes**
   - Write code
   - Add tests
   - Update documentation

4. **Test Your Changes**
   ```bash
   pytest tests/
   black backend/
   pylint backend/
   ```

5. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```

6. **Push to Fork**
   ```bash
   git push origin feature/your-feature
   ```

7. **Create Pull Request**
   - Go to GitHub
   - Click "New Pull Request"
   - Fill in template
   - Link related issues

## Coding Standards

### Python Code Style

We follow PEP 8 with some modifications:

```python
# Good
def scan_port(ip: str, port: int) -> bool:
    """
    Scan a single port on target IP.
    
    Args:
        ip: Target IP address
        port: Port number to scan
    
    Returns:
        True if port is open, False otherwise
    """
    try:
        # Implementation
        return True
    except Exception as e:
        logger.error(f"Error scanning port {port}: {e}")
        return False
```

### Code Formatting

- Use Black for formatting: `black backend/`
- Line length: 100 characters
- Use type hints
- Write docstrings for all functions
- Add comments for complex logic

### Naming Conventions

- **Functions**: `snake_case`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_CASE`
- **Private methods**: `_leading_underscore`

### Import Order

```python
# Standard library
import os
import sys

# Third-party
import asyncio
from scapy.all import IP, TCP

# Local
from backend.config import ScanConfig
from backend.utils import parse_targets
```

### JavaScript/React Style

- Use ES6+ features
- Functional components with hooks
- PropTypes or TypeScript
- ESLint configuration

## Testing

### Writing Tests

```python
import pytest
from backend.scanner import NetworkScanner

class TestScanner:
    """Test scanner functionality"""
    
    def test_scanner_creation(self):
        """Test creating scanner instance"""
        config = ScanConfig()
        scanner = NetworkScanner(config)
        assert scanner.config == config
    
    @pytest.mark.asyncio
    async def test_scan_localhost(self):
        """Test scanning localhost"""
        config = ScanConfig()
        scanner = NetworkScanner(config)
        results = await scanner.scan(['127.0.0.1'])
        assert len(results) > 0
```

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_scanner.py

# Run with coverage
pytest --cov=backend tests/

# Run with verbose output
pytest -v tests/
```

### Test Requirements

- All new features must have tests
- Maintain >80% code coverage
- Tests must pass before PR merge
- Use mocks for network operations

## Pull Request Process

### PR Checklist

- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] All tests pass
- [ ] No merge conflicts
- [ ] Commit messages follow convention
- [ ] PR description is clear

### Commit Message Convention

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code restructuring
- `test`: Adding tests
- `chore`: Maintenance

**Examples:**
```
feat(scanner): add IPv6 support

Implement IPv6 scanning capabilities including:
- IPv6 address parsing
- ICMPv6 ping
- IPv6 port scanning

Closes #123

fix(api): handle timeout errors

Add proper error handling for timeout scenarios
in API scan endpoint.

Fixes #456
```

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How has this been tested?

## Checklist
- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] All tests pass

## Related Issues
Closes #123
```

### Review Process

1. Automated checks run (tests, linting)
2. Maintainer reviews code
3. Address feedback
4. Approval and merge

## Reporting Bugs

### Before Reporting

- Check existing issues
- Verify it's reproducible
- Test on latest version

### Bug Report Template

```markdown
**Describe the bug**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Run command '...'
2. See error

**Expected behavior**
What should happen

**Actual behavior**
What actually happens

**Environment**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.11]
- NetScanner version: [e.g., 1.0.0]

**Additional context**
Any other relevant information
```

## Suggesting Features

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
Description of the problem

**Describe the solution you'd like**
Clear description of desired feature

**Describe alternatives you've considered**
Other approaches you've thought about

**Additional context**
Any other relevant information
```

## Development Guidelines

### Adding New Scan Types

1. Create new method in `port_scanner.py`
2. Add CLI option in `netscanner.py`
3. Update configuration in `config.py`
4. Add tests
5. Update documentation

### Adding New Scripts

1. Create script in `scripts/` directory
2. Implement `async def run(ip, ports, config)` function
3. Add documentation
4. Add tests
5. Update scripts README

### Adding New Output Formats

1. Add method to `OutputManager` class
2. Add CLI option
3. Add tests
4. Update documentation

## Documentation

### Documentation Standards

- Clear and concise
- Include examples
- Keep up to date
- Use proper formatting

### Documentation Locations

- **README.md**: Main documentation
- **INSTALL.md**: Installation instructions
- **EXAMPLES.md**: Usage examples
- **ARCHITECTURE.md**: Technical details
- **Code comments**: Inline documentation
- **Docstrings**: Function documentation

## Community

### Communication Channels

- **GitHub Issues**: Bug reports, feature requests
- **GitHub Discussions**: General questions, ideas
- **Discord**: Real-time chat
- **Email**: support@netscanner.io

### Getting Help

- Read documentation first
- Search existing issues
- Ask in discussions
- Join Discord

## Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

Feel free to reach out:
- Open an issue
- Start a discussion
- Email us
- Join Discord

Thank you for contributing to NetScanner! 🎉
