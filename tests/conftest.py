"""Test configuration and fixtures."""
import pytest
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@pytest.fixture
def agent_setup():
    """Set up test environment with real LLM if available."""
    # Skip LLM tests if OPENAI_API_KEY is not set
    if not os.getenv('OPENAI_API_KEY'):
        pytest.skip("OPENAI_API_KEY environment variable not set")
    return True
