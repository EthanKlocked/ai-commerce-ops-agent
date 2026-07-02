from __future__ import annotations


class CustomerNotFoundError(LookupError):
    """Raised when a requested fixture/demo customer id is not known."""

    def __init__(self, customer_id: str):
        self.customer_id = customer_id
        super().__init__(f"Customer not found: {customer_id}")
