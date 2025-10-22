# Getting Started with AI Agent

This guide will help you set up and start using the AI Agent system.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Gmail account (for email notifications)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/bmbell23/AI_Agent.git
cd AI_Agent
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install the Package

```bash
pip install -e .
```

This installs the package in "editable" mode, so changes to the code are immediately available.

## Configuration

### 1. Set Up Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your email credentials:

```env
GMAIL_APP_PASSWORD="your_app_password_here"
SENDER_EMAIL="your.email@gmail.com"
RECEIVER_EMAIL="your.email@gmail.com"
```

**Important:** You need a Gmail App Password, not your regular Gmail password.

#### How to Generate a Gmail App Password:

1. Go to https://myaccount.google.com/apppasswords
2. Sign in to your Google account
3. Select "Mail" as the app
4. Select "Other" as the device and name it "AI Agent"
5. Click "Generate"
6. Copy the 16-character password (without spaces)
7. Paste it into your `.env` file as `GMAIL_APP_PASSWORD`

**Note:** You must have 2-Step Verification enabled on your Google account to use App Passwords.

### 2. Initialize Configuration

Run the interactive configuration setup:

```bash
ai-agent config init
```

This will:
- Set up email configuration
- Enable/disable modules
- Create the configuration file at `config/config.yaml`

## Verify Installation

### 1. Check Status

```bash
ai-agent status
```

This shows all available modules and their status.

### 2. Test Email Configuration

```bash
ai-agent email test
```

This sends a test email to verify your email setup is working correctly.

## Using the Modules

### Reading Tracker

Track your reading progress:

```bash
# List current readings
ai-agent module reading_tracker list

# Add a new book
ai-agent module reading_tracker add "Book Title" --author "Author Name" --pages 300

# Generate reading report
ai-agent module reading_tracker report
```

### Task Manager

Manage your tasks and projects:

```bash
# List all tasks
ai-agent module task_manager list

# Add a new task
ai-agent module task_manager add "Task title" -d "Description" --priority high --due 2025-10-30

# Mark task as complete
ai-agent module task_manager complete 1

# List projects
ai-agent module task_manager projects

# Generate task report
ai-agent module task_manager report
```

### Budget Tracker

Track your finances:

```bash
# Add an expense
ai-agent module budget_tracker add-expense 50.00 groceries -d "Weekly shopping"

# Add income
ai-agent module budget_tracker add-income 3000.00 salary

# View summary
ai-agent module budget_tracker summary

# List categories
ai-agent module budget_tracker categories

# Set budget for a category
ai-agent module budget_tracker set-budget groceries 500.00

# Generate financial report
ai-agent module budget_tracker report --month 2025-10
```

## Project Structure

```
AI_Agent/
├── src/
│   └── ai_agent/
│       ├── core/              # Core framework
│       │   ├── config.py      # Configuration management
│       │   ├── base_module.py # Base class for modules
│       │   └── module_loader.py # Dynamic module loading
│       ├── services/          # Shared services
│       │   └── email_service.py # Email functionality
│       ├── modules/           # Feature modules
│       │   ├── reading_tracker/
│       │   ├── task_manager/
│       │   └── budget_tracker/
│       └── cli/               # CLI interface
│           └── main.py        # Main CLI entry point
├── config/                    # Configuration files
├── data/                      # Data storage (databases)
├── logs/                      # Log files
├── .env                       # Environment variables (not in git)
└── pyproject.toml            # Project configuration
```

## Troubleshooting

### Email Issues

If you're having trouble sending emails:

1. **Check your credentials:**
   ```bash
   ai-agent config show
   ```

2. **Verify 2-Step Verification is enabled:**
   - Go to https://myaccount.google.com/security
   - Ensure "2-Step Verification" is ON

3. **Generate a new App Password:**
   - Old passwords may expire or be revoked
   - Generate a fresh one at https://myaccount.google.com/apppasswords

4. **Check the error messages:**
   - The email service provides detailed error messages
   - Common issues:
     - Wrong email address
     - Incorrect app password
     - 2-Step Verification not enabled
     - Network connectivity issues

### Module Not Found

If a module isn't loading:

1. Check if it's enabled:
   ```bash
   ai-agent config show
   ```

2. Enable it:
   ```bash
   ai-agent config init
   ```

### Database Issues

If you encounter database errors:

1. Check that the `data/` directory exists and is writable
2. Delete the database file and let it recreate:
   ```bash
   rm data/*.db
   ```

## Next Steps

- **Customize modules:** Each module can be configured in `config/config.yaml`
- **Add data:** Start adding books, tasks, or expenses
- **Set up automation:** Use cron jobs to send daily/weekly reports
- **Extend functionality:** Add new modules or customize existing ones

## Getting Help

- Check the main [README.md](README.md) for overview
- Review module-specific documentation in each module directory
- Check the [GitHub Issues](https://github.com/bmbell23/AI_Agent/issues) for known problems

## Development

If you want to contribute or modify the code:

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Check code style
ruff check src/
```

Enjoy using AI Agent! 🚀

