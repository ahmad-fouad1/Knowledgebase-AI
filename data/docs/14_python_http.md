# HTTP Client Design

An HTTP client should set timeouts, check response status, and handle connection failures. Retries should be bounded and should respect whether an operation is safe to repeat.

Keep authentication headers in configuration or environment variables. Do not commit secrets into source code.
