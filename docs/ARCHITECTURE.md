# AI Agent Architecture

## Overview

AI Agent is a modular, extensible system for managing various aspects of personal productivity. It's designed with a plugin-based architecture that allows easy addition of new modules without modifying the core framework.

## Design Principles

1. **Modularity**: Each feature is a self-contained module
2. **Extensibility**: Easy to add new modules
3. **Separation of Concerns**: Core, services, and modules are independent
4. **Configuration-Driven**: Behavior controlled through config files
5. **CLI-First**: Command-line interface as primary interaction method

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         CLI Layer                            │
│  (ai-agent command with subcommands for each module)        │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                      Core Framework                          │
│  ├── Config: Configuration management                       │
│  ├── ModuleLoader: Dynamic module loading                   │
│  └── BaseModule: Abstract base for all modules              │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼──────┐ ┌──▼──────┐ ┌──▼──────────┐
│   Modules    │ │Services │ │Configuration│
│              │ │         │ │             │
│ ├─ Reading   │ │ ├─Email │ │ ├─ .env    │
│ ├─ Tasks     │ │ ├─DB    │ │ └─ YAML    │
│ └─ Budget    │ │ └─Log   │ │            │
└──────────────┘ └─────────┘ └────────────┘
```

## Core Components

### 1. Configuration System (`core/config.py`)

**Purpose**: Centralized configuration management

**Features**:
- Loads from `.env` and `config.yaml`
- Provides default values
- Module-specific configuration
- Path management (data, logs, config directories)

**Key Methods**:
```python
config = Config()
config.get("email.smtp_server")  # Get value with dot notation
config.set("modules.tasks.enabled", True)  # Set value
config.save()  # Persist to file
config.get_module_config("reading_tracker")  # Get module config
```

### 2. Module System

#### BaseModule (`core/base_module.py`)

**Purpose**: Abstract base class for all modules

**Required Properties**:
- `name`: Module identifier
- `description`: Human-readable description

**Required Methods**:
- `get_cli_commands()`: Returns Click command group

**Optional Methods**:
- `initialize()`: Setup (database, etc.)
- `cleanup()`: Teardown
- `get_status()`: Status information

#### ModuleLoader (`core/module_loader.py`)

**Purpose**: Dynamically discover and load modules

**Features**:
- Auto-discovery of modules in `modules/` directory
- Lazy loading (only load when needed)
- Module validation
- Error handling for failed loads

**Usage**:
```python
loader = ModuleLoader(config)
loader.load_all_modules()  # Load all available
module = loader.get_module("reading_tracker")  # Get specific
enabled = loader.get_enabled_modules()  # Only enabled ones
```

### 3. Services Layer

Shared services available to all modules:

#### EmailService (`services/email_service.py`)

**Purpose**: Send emails via Gmail SMTP

**Features**:
- HTML and plain text emails
- Inline images
- Comprehensive error handling
- Based on proven reading_tracker implementation

**Usage**:
```python
email = EmailService(config)
email.send_simple_email("Subject", "Message")
email.send_email("Subject", html_content, images={...})
email.test_connection()
```

## Module Structure

Each module follows this structure:

```
modules/
└── module_name/
    ├── __init__.py          # Module class definition
    ├── models.py            # Database models (optional)
    ├── services.py          # Business logic (optional)
    └── cli.py               # CLI commands (optional)
```

### Creating a New Module

1. **Create module directory**:
   ```bash
   mkdir -p src/ai_agent/modules/my_module
   ```

2. **Create `__init__.py`**:
   ```python
   import click
   from ...core.base_module import BaseModule
   
   class Module(BaseModule):
       @property
       def name(self) -> str:
           return "my_module"
       
       @property
       def description(self) -> str:
           return "Description of my module"
       
       def get_cli_commands(self) -> click.Group:
           @click.group()
           def mymodule():
               """My module commands."""
               pass
           
           @mymodule.command()
           def hello():
               """Say hello."""
               click.echo("Hello from my module!")
           
           return mymodule
   ```

3. **Enable in config**:
   ```yaml
   modules:
     my_module:
       enabled: true
   ```

4. **Use it**:
   ```bash
   ai-agent module my_module hello
   ```

## Data Flow

### Configuration Loading

```
1. Find project root (.git, pyproject.toml, etc.)
2. Load .env file (environment variables)
3. Load config.yaml (or create default)
4. Merge: .env overrides YAML for sensitive data
5. Provide to modules via Config object
```

### Module Execution

```
1. User runs: ai-agent module <name> <command>
2. CLI loads Config
3. CLI creates ModuleLoader
4. ModuleLoader loads requested module
5. Module returns Click command group
6. Click executes the command
7. Module uses services (email, db, etc.)
```

### Email Sending

```
1. Module calls EmailService.send_email()
2. EmailService reads config (SMTP, credentials)
3. Composes MIME message (HTML, text, images)
4. Connects to SMTP server (TLS)
5. Authenticates with App Password
6. Sends message
7. Returns success/failure
```

## Database Strategy

Each module can have its own database:

```yaml
modules:
  reading_tracker:
    database: "sqlite:///data/reading_tracker.db"
  task_manager:
    database: "sqlite:///data/task_manager.db"
  budget_tracker:
    database: "sqlite:///data/budget_tracker.db"
```

**Benefits**:
- Module independence
- Easier to backup/restore individual modules
- No schema conflicts
- Can use different database types per module

**Shared Database Option**:
```yaml
database:
  url: "sqlite:///data/ai_agent.db"
```

All modules use the same database with table prefixes.

## CLI Design

### Command Structure

```
ai-agent
├── config
│   ├── init      # Interactive setup
│   └── show      # Display configuration
├── status        # Show all modules
├── email
│   └── test      # Test email config
└── module <name> <command>
    ├── reading_tracker
    │   ├── list
    │   ├── add
    │   └── report
    ├── task_manager
    │   ├── list
    │   ├── add
    │   └── complete
    └── budget_tracker
        ├── add-expense
        ├── add-income
        └── summary
```

### Future: Direct Module Commands

Instead of `ai-agent module reading_tracker list`, we can add:

```bash
ai-agent reading list
ai-agent tasks add "Task name"
ai-agent budget summary
```

This requires registering module commands directly with the main CLI.

## Extension Points

### 1. New Modules

Add any functionality as a module:
- Habit tracker
- Fitness logger
- Journal/diary
- Password manager
- Note-taking system

### 2. New Services

Add shared services:
- Database service (SQLAlchemy wrapper)
- Notification service (push notifications)
- API clients (OpenAI, weather, etc.)
- Report generator (PDF, Excel)

### 3. New Output Formats

Modules can output in various formats:
- Terminal (Rich tables, colors)
- Email (HTML reports)
- Web (Flask/FastAPI dashboard)
- Mobile (API for mobile app)

## Security Considerations

1. **Credentials**:
   - Never commit `.env` file
   - Use App Passwords, not main passwords
   - Rotate credentials regularly

2. **Database**:
   - SQLite files in `data/` directory
   - Not exposed to network
   - Regular backups recommended

3. **Email**:
   - TLS encryption for SMTP
   - Validate email addresses
   - Rate limiting (future)

## Performance Considerations

1. **Lazy Loading**:
   - Modules loaded only when needed
   - Configuration loaded once

2. **Database**:
   - SQLite for simplicity
   - Can upgrade to PostgreSQL for multi-user

3. **Caching**:
   - Configuration cached in memory
   - Module instances reused

## Testing Strategy

1. **Unit Tests**:
   - Test each module independently
   - Mock services (email, database)
   - Test configuration loading

2. **Integration Tests**:
   - Test module interactions
   - Test CLI commands
   - Test email sending (with test account)

3. **End-to-End Tests**:
   - Full workflow tests
   - User scenario tests

## Future Enhancements

### Short Term
- [ ] Database models and migrations
- [ ] Full reading tracker implementation
- [ ] Task manager with projects
- [ ] Budget tracker with categories

### Medium Term
- [ ] Web dashboard
- [ ] API server
- [ ] Mobile app
- [ ] Cloud sync

### Long Term
- [ ] AI-powered insights
- [ ] Natural language interface
- [ ] Multi-user support
- [ ] Plugin marketplace

## Comparison with reading_tracker

| Aspect | reading_tracker | AI Agent |
|--------|----------------|----------|
| Purpose | Single-purpose (reading) | Multi-purpose (extensible) |
| Architecture | Monolithic | Modular |
| Configuration | Hardcoded paths | Flexible config system |
| Email | Tightly coupled | Shared service |
| Extensibility | Difficult | Easy (plugin system) |
| CLI | Custom scripts | Unified CLI |

## Contributing

To contribute a new module:

1. Follow the module structure
2. Inherit from `BaseModule`
3. Implement required methods
4. Add tests
5. Update documentation
6. Submit pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

