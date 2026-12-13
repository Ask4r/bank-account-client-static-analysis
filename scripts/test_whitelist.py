"""Pytest invokes the autouse fixture and unittest.mock reads these attributes."""
from unittest.mock import Mock
from TestServerClientSystem import TestServerClientSystem

TestServerClientSystem.server_for_tests
Mock.return_value
Mock.side_effect
