# Model registry and metadata

Store model metadata only: ID, source/upstream URL, exact revision, license, quantization, runtime compatibility, artifact SHA-256, size and test status. Do not commit model weights to ordinary Git history. Verify license and hashes before allowing a model to load.
