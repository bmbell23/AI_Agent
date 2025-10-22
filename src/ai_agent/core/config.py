"""Configuration management for AI Agent."""

import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml
from dotenv import load_dotenv


class Config:
    """Centralized configuration management."""

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration.
        
        Args:
            config_path: Path to configuration file. If None, uses default.
        """
        self.root_dir = self._find_project_root()
        self.config_dir = self.root_dir / "config"
        self.data_dir = self.root_dir / "data"
        self.logs_dir = self.root_dir / "logs"
        
        # Ensure directories exist
        self.config_dir.mkdir(exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        # Load environment variables
        env_file = self.root_dir / ".env"
        if env_file.exists():
            load_dotenv(env_file)
        
        # Load YAML configuration
        if config_path is None:
            config_path = self.config_dir / "config.yaml"
        
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        
        if config_path.exists():
            self._load_config()
        else:
            self._create_default_config()
    
    def _find_project_root(self) -> Path:
        """Find the project root directory.
        
        Returns:
            Path to project root.
        """
        current = Path(__file__).resolve()
        
        # Look for markers of project root
        markers = [".git", "pyproject.toml", "setup.py", ".project-root"]
        
        for parent in [current] + list(current.parents):
            if any((parent / marker).exists() for marker in markers):
                return parent
        
        # Default to current working directory
        return Path.cwd()
    
    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        with open(self.config_path, 'r') as f:
            self._config = yaml.safe_load(f) or {}
    
    def _create_default_config(self) -> None:
        """Create default configuration file."""
        default_config = {
            "agent": {
                "name": "AI Agent",
                "version": "0.1.0",
            },
            "database": {
                "url": os.getenv("DATABASE_URL", f"sqlite:///{self.data_dir}/ai_agent.db"),
            },
            "email": {
                "enabled": True,
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": os.getenv("SENDER_EMAIL", ""),
                "receiver_email": os.getenv("RECEIVER_EMAIL", ""),
            },
            "modules": {
                "reading_tracker": {
                    "enabled": True,
                    "database": f"sqlite:///{self.data_dir}/reading_tracker.db",
                },
                "task_manager": {
                    "enabled": True,
                    "database": f"sqlite:///{self.data_dir}/task_manager.db",
                },
                "budget_tracker": {
                    "enabled": True,
                    "database": f"sqlite:///{self.data_dir}/budget_tracker.db",
                },
            },
            "logging": {
                "level": "INFO",
                "file": str(self.logs_dir / "ai_agent.log"),
            },
        }
        
        self._config = default_config
        self.save()
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'email.smtp_server')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value.
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self) -> None:
        """Save configuration to file."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.config_path, 'w') as f:
            yaml.dump(self._config, f, default_flow_style=False, sort_keys=False)
    
    def get_module_config(self, module_name: str) -> Dict[str, Any]:
        """Get configuration for a specific module.
        
        Args:
            module_name: Name of the module
            
        Returns:
            Module configuration dictionary
        """
        return self.get(f"modules.{module_name}", {})
    
    def is_module_enabled(self, module_name: str) -> bool:
        """Check if a module is enabled.
        
        Args:
            module_name: Name of the module
            
        Returns:
            True if module is enabled, False otherwise
        """
        return self.get(f"modules.{module_name}.enabled", False)
    
    @property
    def email_config(self) -> Dict[str, Any]:
        """Get email configuration."""
        return {
            "smtp_server": self.get("email.smtp_server"),
            "smtp_port": self.get("email.smtp_port"),
            "sender_email": self.get("email.sender_email") or os.getenv("SENDER_EMAIL"),
            "receiver_email": self.get("email.receiver_email") or os.getenv("RECEIVER_EMAIL"),
            "password": os.getenv("GMAIL_APP_PASSWORD"),
        }
    
    @property
    def database_url(self) -> str:
        """Get main database URL."""
        return self.get("database.url", f"sqlite:///{self.data_dir}/ai_agent.db")

