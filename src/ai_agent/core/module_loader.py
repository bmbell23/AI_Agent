"""Module loader for dynamically loading AI Agent modules."""

import importlib
import pkgutil
from typing import Dict, List, Type
from pathlib import Path

from .base_module import BaseModule
from .config import Config


class ModuleLoader:
    """Loads and manages AI Agent modules."""

    def __init__(self, config: Config):
        """Initialize module loader.
        
        Args:
            config: Global configuration object
        """
        self.config = config
        self._modules: Dict[str, BaseModule] = {}
    
    def discover_modules(self) -> List[str]:
        """Discover available modules.
        
        Returns:
            List of module names
        """
        modules_path = Path(__file__).parent.parent / "modules"
        
        if not modules_path.exists():
            return []
        
        module_names = []
        for item in modules_path.iterdir():
            if item.is_dir() and not item.name.startswith('_'):
                # Check if it has an __init__.py
                if (item / "__init__.py").exists():
                    module_names.append(item.name)
        
        return module_names
    
    def load_module(self, module_name: str) -> BaseModule:
        """Load a specific module.
        
        Args:
            module_name: Name of the module to load
            
        Returns:
            Loaded module instance
            
        Raises:
            ImportError: If module cannot be loaded
            ValueError: If module doesn't have a Module class
        """
        if module_name in self._modules:
            return self._modules[module_name]
        
        try:
            # Import the module
            module_path = f"ai_agent.modules.{module_name}"
            module = importlib.import_module(module_path)
            
            # Look for a class named 'Module' that inherits from BaseModule
            if not hasattr(module, 'Module'):
                raise ValueError(f"Module {module_name} does not have a 'Module' class")
            
            module_class = getattr(module, 'Module')
            
            if not issubclass(module_class, BaseModule):
                raise ValueError(
                    f"Module class in {module_name} does not inherit from BaseModule"
                )
            
            # Instantiate the module
            module_instance = module_class(self.config)
            self._modules[module_name] = module_instance
            
            return module_instance
        
        except ImportError as e:
            raise ImportError(f"Failed to import module {module_name}: {e}")
    
    def load_all_modules(self) -> Dict[str, BaseModule]:
        """Load all available modules.
        
        Returns:
            Dictionary of module name to module instance
        """
        module_names = self.discover_modules()
        
        for module_name in module_names:
            try:
                self.load_module(module_name)
            except (ImportError, ValueError) as e:
                print(f"Warning: Failed to load module {module_name}: {e}")
        
        return self._modules
    
    def get_module(self, module_name: str) -> BaseModule:
        """Get a loaded module.
        
        Args:
            module_name: Name of the module
            
        Returns:
            Module instance
            
        Raises:
            KeyError: If module is not loaded
        """
        if module_name not in self._modules:
            raise KeyError(f"Module {module_name} is not loaded")
        
        return self._modules[module_name]
    
    def get_enabled_modules(self) -> Dict[str, BaseModule]:
        """Get all enabled modules.
        
        Returns:
            Dictionary of enabled modules
        """
        return {
            name: module
            for name, module in self._modules.items()
            if module.enabled
        }
    
    @property
    def modules(self) -> Dict[str, BaseModule]:
        """Get all loaded modules."""
        return self._modules

