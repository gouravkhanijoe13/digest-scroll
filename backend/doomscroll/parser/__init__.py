"""Stage 1: PDF parsing. Pure tool, no LLM."""

from .pdf_extractor import extract

__all__ = ["extract"]
