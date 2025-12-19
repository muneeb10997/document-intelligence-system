"""
Base Agent
Abstract base class for all agents in the system
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract base class for all agents
    
    Defines the interface that all agents must implement.
    Provides common functionality like logging and error handling.
    
    Design Pattern: Template Method Pattern
    - Defines the skeleton of agent operations
    - Subclasses implement specific behavior
    """
    
    def __init__(self, agent_name: str):
        """
        Initialize base agent
        
        Args:
            agent_name: Name of the agent (for logging)
        """
        self.agent_name = agent_name
        self.logger = logging.getLogger(f"{__name__}.{agent_name}")
        self.logger.info(f"{agent_name} initialized")
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main processing method - must be implemented by subclasses
        
        Args:
            input_data: Dictionary containing input parameters
            
        Returns:
            Dictionary containing processing results
            
        Raises:
            AgentError: If processing fails
        """
        pass
    
    def validate_input(self, input_data: Dict[str, Any], required_keys: list) -> None:
        """
        Validate that input contains required keys
        
        Args:
            input_data: Input dictionary to validate
            required_keys: List of required key names
            
        Raises:
            ValueError: If required keys are missing
        """
        missing_keys = [key for key in required_keys if key not in input_data]
        if missing_keys:
            raise ValueError(
                f"{self.agent_name}: Missing required keys: {', '.join(missing_keys)}"
            )
    
    def log_start(self, operation: str) -> None:
        """Log the start of an operation"""
        self.logger.info(f"{self.agent_name}: Starting {operation}")
    
    def log_success(self, operation: str, details: str = "") -> None:
        """Log successful completion of an operation"""
        message = f"{self.agent_name}: {operation} completed successfully"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_error(self, operation: str, error: Exception) -> None:
        """Log an error during operation"""
        self.logger.error(
            f"{self.agent_name}: {operation} failed - {str(error)}",
            exc_info=True
        )
    
    def get_agent_info(self) -> Dict[str, str]:
        """
        Get information about this agent
        
        Returns:
            Dictionary with agent metadata
        """
        return {
            'agent_name': self.agent_name,
            'agent_type': self.__class__.__name__,
            'status': 'active'
        }
