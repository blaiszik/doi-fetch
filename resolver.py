"""
DOI to BibTeX resolver module.

This module provides functionality to resolve Digital Object Identifiers (DOIs)
to BibTeX format using content negotiation with the doi.org resolver.
"""

import requests


class DOIResolutionError(Exception):
    """Base exception for DOI resolution errors."""

    pass


class DOINotFoundError(DOIResolutionError):
    """Raised when a DOI cannot be found (404)."""

    pass


class DOIFormatNotSupportedError(DOIResolutionError):
    """Raised when the requested format is not supported (406)."""

    pass


def resolve_doi_to_bibtex(doi: str) -> str:
    """
    Resolve a DOI to its BibTeX representation.

    Uses content negotiation with doi.org to retrieve BibTeX metadata
    for the given DOI.

    Args:
        doi: The Digital Object Identifier to resolve. Can be provided as:
             - Full URL: https://doi.org/10.1234/example
             - DOI with prefix: doi:10.1234/example
             - Raw DOI: 10.1234/example

    Returns:
        The BibTeX entry as a string.

    Raises:
        DOINotFoundError: If the DOI does not exist (HTTP 404).
        DOIFormatNotSupportedError: If BibTeX format is not available (HTTP 406).
        DOIResolutionError: For other resolution failures.
        ValueError: If the DOI string is empty or invalid.
    """
    if not doi or not doi.strip():
        raise ValueError("DOI cannot be empty")

    # Normalize the DOI
    doi = doi.strip()

    # Remove common prefixes to get the raw DOI
    if doi.startswith("https://doi.org/"):
        doi = doi[len("https://doi.org/") :]
    elif doi.startswith("http://doi.org/"):
        doi = doi[len("http://doi.org/") :]
    elif doi.startswith("doi:"):
        doi = doi[len("doi:") :]

    # Validate DOI format (should start with 10.)
    if not doi.startswith("10."):
        raise ValueError(f"Invalid DOI format: {doi}. DOIs must start with '10.'")

    # Construct the resolution URL
    url = f"https://doi.org/{doi}"

    # Set headers for content negotiation
    headers = {"Accept": "application/x-bibtex"}

    try:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
    except requests.exceptions.Timeout:
        raise DOIResolutionError(f"Request timed out while resolving DOI: {doi}")
    except requests.exceptions.ConnectionError:
        raise DOIResolutionError(f"Connection error while resolving DOI: {doi}")
    except requests.exceptions.RequestException as e:
        raise DOIResolutionError(f"Request failed for DOI {doi}: {e}")

    # Handle response status codes
    if response.status_code == 200:
        return response.text
    elif response.status_code == 404:
        raise DOINotFoundError(f"DOI not found: {doi}")
    elif response.status_code == 406:
        raise DOIFormatNotSupportedError(
            f"BibTeX format not available for DOI: {doi}"
        )
    else:
        raise DOIResolutionError(
            f"Failed to resolve DOI {doi}: HTTP {response.status_code}"
        )
