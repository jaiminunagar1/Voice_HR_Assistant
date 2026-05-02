"""
This module defines the custom exception hierarchy for the application.
Provides structured exception handling with HTTP status codes and error categorization.
"""

from typing import Optional, Dict, Any
import traceback

__all__ = [
    "BaseApplicationException",
    "CoreException",
    "DataException",
    "ValidationException",
    "FileProcessingException",
    "ExternalAPIException",
    "AuthenticationException",
    "ConfigurationException",
    "ResourceNotFoundException",
]


class BaseApplicationException(Exception):
    """
    Base exception class for all application-specific exceptions.
    Provides consistent error structure with status codes and context.
    """
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        """
        Initialize the exception with message, status code, and optional context.

        Args:
            message: Human-readable error message
            status_code: HTTP status code (default: 500)
            error_code: Application-specific error code for programmatic handling
            details: Additional error context/details
            original_exception: Original exception that caused this error (for chaining)
        """
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or self.__class__.__name__
        self.details = details or {}
        self.original_exception = original_exception
        
        # Store traceback for logging
        if original_exception:
            self.traceback = traceback.format_exception(
                type(original_exception),
                original_exception,
                original_exception.__traceback__
            )
        else:
            self.traceback = traceback.format_exc()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert exception to dictionary for JSON serialization.

        Returns:
            Dictionary representation of the exception
        """
        result = {
            "error_code": self.error_code,
            "message": self.message,
            "status_code": self.status_code
        }
        
        if self.details:
            result["details"] = self.details
            
        return result
    
    def __str__(self) -> str:
        """String representation of the exception."""
        return f"{self.__class__.__name__}({self.status_code}): {self.message}"


class CoreException(BaseApplicationException):
    """
    Exception raised for errors related to core application logic.
    """
    
    def __init__(
        self,
        message: str = "A core logic exception occurred.",
        status_code: int = 500,
        error_code: str = "CORE_ERROR",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        super().__init__(message, status_code, error_code, details, original_exception)


class  DataException(BaseApplicationException):
    """
    Exception raised for errors related to data handling or processing.
    Includes database errors, data validation errors, etc.
    """
    
    def __init__(
        self,
        message: str = "A data handling exception occurred.",
        status_code: int = 500,
        error_code: str = "DATA_ERROR",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        super().__init__(message, status_code, error_code, details, original_exception)


class ValidationException(BaseApplicationException):
    """
    Exception raised for input validation errors.
    """
    
    def __init__(
        self,
        message: str = "Validation error occurred.",
        status_code: int = 400,
        error_code: str = "VALIDATION_ERROR",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        super().__init__(message, status_code, error_code, details, original_exception)


class FileProcessingException(BaseApplicationException):
    """
    Exception raised for file processing errors.
    """
    
    def __init__(
        self,
        message: str = "File processing error occurred.",
        status_code: int = 422,
        error_code: str = "FILE_PROCESSING_ERROR",
        file_path: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        if file_path:
            details = details or {}
            details["file_path"] = file_path
        super().__init__(message, status_code, error_code, details, original_exception)


class ExternalAPIException(BaseApplicationException):
    """
    Exception raised for external API call failures.
    """
    
    def __init__(
        self,
        message: str = "External API call failed.",
        status_code: int = 502,
        error_code: str = "EXTERNAL_API_ERROR",
        api_name: Optional[str] = None,
        api_status_code: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        if api_name:
            details = details or {}
            details["api_name"] = api_name
        if api_status_code:
            details = details or {}
            details["api_status_code"] = api_status_code
        super().__init__(message, status_code, error_code, details, original_exception)


class AuthenticationException(BaseApplicationException):
    """
    Exception raised for authentication/authorization errors.
    """
    
    def __init__(
        self,
        message: str = "Authentication failed.",
        status_code: int = 401,
        error_code: str = "AUTH_ERROR",
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        super().__init__(message, status_code, error_code, details, original_exception)


class ConfigurationException(BaseApplicationException):
    """
    Exception raised for configuration/environment errors.
    """
    
    def __init__(
        self,
        message: str = "Configuration error occurred.",
        status_code: int = 500,
        error_code: str = "CONFIG_ERROR",
        missing_vars: Optional[list] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        if missing_vars:
            details = details or {}
            details["missing_environment_variables"] = missing_vars
        super().__init__(message, status_code, error_code, details, original_exception)


class ResourceNotFoundException(BaseApplicationException):
    """
    Exception raised when a requested resource is not found.
    """
    
    def __init__(
        self,
        message: str = "Resource not found.",
        status_code: int = 404,
        error_code: str = "RESOURCE_NOT_FOUND",
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ) -> None:
        if resource_type:
            details = details or {}
            details["resource_type"] = resource_type
        if resource_id:
            details = details or {}
            details["resource_id"] = resource_id
        super().__init__(message, status_code, error_code, details, original_exception)
