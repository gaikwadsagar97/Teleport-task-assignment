"""Tests for the Query Expansion module — mocking the GCP SDK."""

from unittest.mock import MagicMock, patch

import pytest

from src.query_expansion import GeminiQueryExpander, MockQueryExpander


class TestMockQueryExpander:
    """Tests for the deterministic mock expander."""

    def test_peak_load_expansion(self):
        expander = MockQueryExpander()
        result = expander.expand("How does the system handle peak load?")
        assert "auto-scaling" in result
        assert "load balancing" in result

    def test_security_expansion(self):
        expander = MockQueryExpander()
        result = expander.expand("What security measures are in place?")
        assert "authentication" in result
        assert "encryption" in result

    def test_data_pipeline_expansion(self):
        expander = MockQueryExpander()
        result = expander.expand("Describe the data pipeline")
        assert "ETL" in result
        assert "stream processing" in result

    def test_fallback_expansion(self):
        expander = MockQueryExpander()
        result = expander.expand("Random unmatched query")
        assert "Random unmatched query" in result
        assert "system architecture" in result

    def test_case_insensitive_matching(self):
        expander = MockQueryExpander()
        result = expander.expand("PEAK LOAD handling")
        assert "auto-scaling" in result


class TestGeminiQueryExpanderMocked:
    """
    Tests for GeminiQueryExpander with the Google GenAI SDK fully mocked.

    This simulates:
        from google import genai
        client = genai.Client(api_key=...)
        response = client.models.generate_content(model=..., contents=...)
    """

    @patch.dict("os.environ", {"GOOGLE_API_KEY": "test-key-12345"})
    def test_gemini_expander_calls_model(self):
        """Verify the expander calls the Gemini model and returns its text."""
        # Arrange: mock the genai.Client
        mock_response = MagicMock()
        mock_response.text = "expanded query about load balancing and scaling"

        mock_client_instance = MagicMock()
        mock_client_instance.models.generate_content.return_value = mock_response

        with patch("google.genai.Client", return_value=mock_client_instance):
            expander = GeminiQueryExpander()
            result = expander.expand("peak load")

        # Assert
        assert result == "expanded query about load balancing and scaling"
        mock_client_instance.models.generate_content.assert_called_once()

    @patch.dict("os.environ", {}, clear=True)
    def test_gemini_expander_raises_without_api_key(self):
        """Must raise EnvironmentError when GOOGLE_API_KEY is missing."""
        with pytest.raises(EnvironmentError, match="GOOGLE_API_KEY"):
            GeminiQueryExpander()
