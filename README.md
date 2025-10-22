# AI Agent - Multi-Purpose Personal Assistant

A modular AI agent system for managing various aspects of your life through a unified CLI interface.

## Features

- **Reading Tracker**: Track books, reading progress, and generate reports
- **Task Manager**: Manage tasks, projects, and deadlines
- **Budget Tracker**: Track expenses, income, and financial goals
- **Extensible**: Easy to add new modules

## Quick Start

```bash
# Install dependencies
pip install -e .

# Configure the agent
ai-agent config init

# Use a specific module
ai-agent reading --help
ai-agent tasks --help
ai-agent budget --help
```

## Project Structure

```
ai-agent/
├── src/
│   ├── core/           # Core framework
│   ├── modules/        # Feature modules
│   ├── services/       # Shared services
│   └── cli/            # CLI interface
├── config/             # Configuration files
├── data/               # Data storage
└── tests/              # Test suite
```

## Modules

### Reading Tracker
Track your reading habits, manage book inventory, and receive daily progress reports.

### Task Manager
Organize tasks, set priorities, track deadlines, and manage projects.

### Budget Tracker
Monitor expenses, track income, set budgets, and analyze spending patterns.

## Configuration

Create a `.env` file in the project root:

```env
# Email Configuration (for reports and notifications)
GMAIL_APP_PASSWORD="your_app_password"
SENDER_EMAIL="your.email@gmail.com"
RECEIVER_EMAIL="your.email@gmail.com"

# Database Configuration
DATABASE_URL="sqlite:///data/ai_agent.db"
```

## Development

```bash
# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
ruff check src/
```

## License

MIT License

