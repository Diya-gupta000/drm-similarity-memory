"""Exploratory transformer/LLM behavioral false-memory experiment.

This possible extension compares model behavior with human DRM false memory.
It is separate from transformer embeddings as a similarity representation and
cannot replace or tune the primary human-memory analysis. Response collection
is unimplemented.

Document preparation now delegates to the fail-closed data-only gate below.
It needs supplied filler/placement, tokenizer, prompt templates and capacity
settings; response collection remains unimplemented. Importing it loads no model.
"""

from tools.prepare_transformer_documents import prepare_batch as prepare_documents
