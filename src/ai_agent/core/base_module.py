"""Base module class for AI Agent modules."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import click
from .config import Config


class BaseModule(ABC):
    """Base class for all AI Agent modules."""

    def __init__(self, config: Config):
        """Initialize the module.
        
        Args:
            config: Global configuration object
        """
        self.config = config
        self.module_config = config.get_module_config(self.name)
        self.enabled = config.is_module_enabled(self.name)
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Module name (used for configuration and CLI).
        
        Returns:
            Module name as string
        """
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Module description.
        
        Returns:
            Module description as string
        """
        pass
    
    @abstractmethod
    def get_cli_commands(self) -> click.Group:
        """Get CLI command group for this module.
        
        Returns:
            Click command group
        """
        pass
    
    def initialize(self) -> None:
        """Initialize module (database, etc.).
        
        Override this method to perform module-specific initialization.
        """
        pass
    
    def cleanup(self) -> None:
        """Cleanup module resources.
        
        Override this method to perform module-specific cleanup.
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """Get module status information.
        
        Returns:
            Dictionary with status information
        """
        return {
            "name": self.name,
            "enabled": self.enabled,
            "description": self.description,
        }

