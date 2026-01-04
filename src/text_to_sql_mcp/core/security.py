"""Query validation and security checks."""

import re

from .settings import get_settings


class QueryValidationError(Exception):
    """Raised when a query fails validation."""

    pass


class QueryValidator:
    """Validates SQL queries for safety and compliance."""

    # Keywords that modify data (forbidden in read-only mode)
    WRITE_KEYWORDS = {
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "CREATE",
        "ALTER",
        "TRUNCATE",
        "GRANT",
        "REVOKE",
        "COMMIT",
        "ROLLBACK",
        "SAVEPOINT",
    }

    # Potentially dangerous functions
    DANGEROUS_FUNCTIONS = {
        "pg_read_file",
        "pg_ls_dir",
        "pg_sleep",
        "pg_terminate_backend",
        "pg_cancel_backend",
        "copy",
        "lo_import",
        "lo_export",
    }

    def __init__(self):
        self.settings = get_settings()

    def validate(self, query: str) -> tuple[bool, str]:
        """Validate a SQL query."""

        if not query or not query.strip():
            return False, "Query cannot be empty"

        normalized = self._normalize_query(query)

        # Check for write operations if in read-only mode
        if self.settings.read_only:
            if self._contains_write_operation(normalized):
                return False, "Write operations are not allowed in read-only mode"

        if self._contains_dangerous_function(normalized):
            return (
                False,
                "Query contains potentially dangerous functions that are not allowed",
            )

        # Check for multiple statements (basic check)
        if self._contains_multiple_statements(query):
            return False, "Multiple statements are not allowed"

        return True, ""

    def validate_or_raise(self, query: str) -> None:
        """Validate a query and raise an exception if invalid."""

        is_valid, error_message = self.validate(query)
        if not is_valid:
            raise QueryValidationError(error_message)

    def _normalize_query(self, query: str) -> str:
        """Normalize query by removing comments and converting to uppercase."""

        # Remove single-line comments
        query = re.sub(r"--[^\n]*", "", query)
        # Remove multi-line comments
        query = re.sub(r"/\*.*?\*/", "", query, flags=re.DOTALL)
        # Convert to uppercase for keyword matching
        return query.upper()

    def _contains_write_operation(self, normalized_query: str) -> bool:
        """Check if query contains write operations."""

        for keyword in self.WRITE_KEYWORDS:
            # Use word boundaries to avoid false positives
            if re.search(rf"\b{keyword}\b", normalized_query):
                return True
        return False

    def _contains_dangerous_function(self, normalized_query: str) -> bool:
        """Check if query contains dangerous functions."""

        for func in self.DANGEROUS_FUNCTIONS:
            if re.search(rf"\b{func}\b", normalized_query):
                return True
        return False

    def _contains_multiple_statements(self, query: str) -> bool:
        """Check if query contains multiple statements (basic check)."""

        # Remove string literals to avoid false positives
        cleaned = re.sub(r"'[^']*'", "", query)
        semicolons = cleaned.count(";")

        # Allow one trailing semicolon
        return semicolons > 1 or (semicolons == 1 and not cleaned.strip().endswith(";"))


_validator: QueryValidator = None


def get_validator() -> QueryValidator:
    """Get or create the global query validator instance."""

    global _validator
    if _validator is None:
        _validator = QueryValidator()
    return _validator
