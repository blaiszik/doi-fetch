"""
Tests for the DOI resolver module.
"""

import pytest
from resolver import (
    resolve_doi_to_bibtex,
    DOINotFoundError,
    DOIFormatNotSupportedError,
    DOIResolutionError,
)


class TestResolveDOIToBibtex:
    """Tests for the resolve_doi_to_bibtex function."""

    def test_resolve_valid_doi(self):
        """Test resolving a known valid DOI."""
        # This is the example DOI from the project description
        doi = "10.1088/2632-2153/ae011a"
        result = resolve_doi_to_bibtex(doi)

        assert result is not None
        assert len(result) > 0
        assert "@" in result  # BibTeX entries start with @

    def test_resolve_doi_with_https_prefix(self):
        """Test resolving a DOI with https://doi.org/ prefix."""
        doi = "https://doi.org/10.1088/2632-2153/ae011a"
        result = resolve_doi_to_bibtex(doi)

        assert result is not None
        assert "@" in result

    def test_resolve_doi_with_doi_prefix(self):
        """Test resolving a DOI with doi: prefix."""
        doi = "doi:10.1088/2632-2153/ae011a"
        result = resolve_doi_to_bibtex(doi)

        assert result is not None
        assert "@" in result

    def test_empty_doi_raises_value_error(self):
        """Test that empty DOI raises ValueError."""
        with pytest.raises(ValueError, match="cannot be empty"):
            resolve_doi_to_bibtex("")

    def test_whitespace_doi_raises_value_error(self):
        """Test that whitespace-only DOI raises ValueError."""
        with pytest.raises(ValueError, match="cannot be empty"):
            resolve_doi_to_bibtex("   ")

    def test_invalid_doi_format_raises_value_error(self):
        """Test that invalid DOI format raises ValueError."""
        with pytest.raises(ValueError, match="Invalid DOI format"):
            resolve_doi_to_bibtex("invalid-doi")

    def test_nonexistent_doi_raises_not_found_error(self):
        """Test that a nonexistent DOI raises DOINotFoundError."""
        # This DOI should not exist
        with pytest.raises(DOINotFoundError):
            resolve_doi_to_bibtex("10.1234/this-doi-does-not-exist-xyz123")
