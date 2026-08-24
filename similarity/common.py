"""Shared contract for confirmatory similarity representations.

Each representation must return exactly 15 ordered, finite lure-to-studied-word
scores for a complete DRM list, together with enough metadata to identify the
representation and its frozen preprocessing policy. This module will own
shared validation and result types; it intentionally implements none yet.
"""
