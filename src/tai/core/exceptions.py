"""
tai.core.exceptions - Exception hierarchy

Custom exceptions for the tai package.
"""


class TaiError(Exception):
    """Base exception for all tai errors."""
    
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self):
        if self.details:
            return f"{self.message} - Details: {self.details}"
        return self.message


class AuthenticationError(TaiError):
    """Raised when authentication fails."""
    
    def __init__(self, provider: str, message: str = None):
        self.provider = provider
        msg = message or f"Authentication failed for {provider}"
        super().__init__(msg, {"provider": provider})


class BrokerError(TaiError):
    """Raised when a broker operation fails."""
    
    def __init__(self, broker: str, operation: str, message: str = None):
        self.broker = broker
        self.operation = operation
        msg = message or f"Broker error: {operation} failed for {broker}"
        super().__init__(msg, {"broker": broker, "operation": operation})


class DataNotFoundError(TaiError):
    """Raised when requested data is not found."""
    
    def __init__(self, data_type: str, identifier: str, message: str = None):
        self.data_type = data_type
        self.identifier = identifier
        msg = message or f"{data_type} not found: {identifier}"
        super().__init__(msg, {"data_type": data_type, "identifier": identifier})


class RateLimitError(TaiError):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, provider: str, retry_after: int = None, message: str = None):
        self.provider = provider
        self.retry_after = retry_after
        msg = message or f"Rate limit exceeded for {provider}"
        details = {"provider": provider}
        if retry_after:
            details["retry_after"] = retry_after
        super().__init__(msg, details)


class ValidationError(TaiError):
    """Raised when input validation fails."""
    
    def __init__(self, field: str, value: any, message: str = None):
        self.field = field
        self.value = value
        msg = message or f"Invalid value for {field}: {value}"
        super().__init__(msg, {"field": field, "value": str(value)})


class OrderError(TaiError):
    """Raised when an order operation fails."""
    
    def __init__(self, broker: str, order_id: str = None, message: str = None):
        self.broker = broker
        self.order_id = order_id
        msg = message or f"Order error for {broker}"
        details = {"broker": broker}
        if order_id:
            details["order_id"] = order_id
        super().__init__(msg, details)


class ConnectionError(TaiError):
    """Raised when connection to a provider fails."""
    
    def __init__(self, provider: str, message: str = None):
        self.provider = provider
        msg = message or f"Connection failed for {provider}"
        super().__init__(msg, {"provider": provider})
