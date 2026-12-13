# Changelog

All notable changes to API Diagnostics Copilot are documented
in this file.

This project follows Semantic Versioning.

## [1.0.2] - Unreleased

### Added

- Structured payment failure codes and failure reasons.
- Backward-compatible database schema migration.
- Atomic persistence of payment outcomes and failure evidence.
- Deterministic transaction evidence classification.
- Application-generated disclosures for incomplete failure evidence.
- Application-level documentation retrieval enforcement for
  recognized troubleshooting requests.
- Five additional automated payment diagnostic validation scenarios.
- Manual AI scenario validation for Traditional RAG and Agentic MCP.

### Changed

- Enhanced transaction diagnostics with recipient information,
  failure codes and failure reasons.
- Improved RAG retrieval using recorded transaction failure evidence.
- Enhanced MCP tool descriptions and diagnostic instructions.
- Updated knowledge base with payment failure scenarios and
  remediation guidance.
- Improved separation of payment processing and webhook delivery
  outcomes in AI investigations.
- Expanded automated regression coverage from 17 to 22 scenarios.
- Updated CI configuration to start asynchronous payment and
  webhook delivery workers.
- Expanded technical documentation and architecture decisions.

### Fixed

- Missing recorded failure information for newly failed payments.
- Premature agent responses without documentation retrieval
  for recognized troubleshooting requests.
- Missing application-level disclosure when historical payment
  failure evidence is incomplete.

### Known Limitations

- Historical failed payments may not contain recorded failure
  codes or reasons.
- Agentic responses may overstate inferred root causes despite
  application-generated evidence disclosures.
- Traditional RAG may recommend unnecessary investigations
  for successfully processed transactions.
- Documentation retrieval enforcement relies on keyword-based
  intent detection.
- Comprehensive AI output validation remains a future enhancement.

### Validation

- 22 automated regression scenarios passed locally.
- Three simulated payment scenarios manually evaluated across
  Traditional RAG and Agentic MCP.
- Manual AI validation resulted in four passes and two partial
  passes across six scenario-mode combinations.
- GitHub Actions validation pending.

## [1.0.1] - 2026-12-10

### Changed

- Transitioned to a proprietary Source-Available License.
- Updated repository licensing documentation.
- Updated machine-readable citation metadata.
- Preserved previously granted MIT license permissions for v1.0.0.

### Publication

- Zenodo DOI: https://doi.org/10.5281/zenodo.25072552

## [1.0.0] - 2026-12-04

### Added

- FastAPI-based simulated payment platform.
- API key and OAuth 2.0 authentication.
- JWT-based authorization and tenant isolation.
- Idempotent payment creation.
- Asynchronous payment processing.
- Transactional outbox architecture.
- Reliable webhook delivery with retries and dead-letter handling.
- HMAC signature verification and receiver-side deduplication.
- Operational observability dashboard.
- Traditional Retrieval-Augmented Generation.
- Agentic AI investigations using Model Context Protocol.
- Local LLM inference using Ollama.
- Semantic documentation retrieval using ChromaDB.
- Conversational investigation context.
- Transparent MCP tool execution history.
- Baseline AI reliability safeguards.
- Docker-based deployment.
- Automated regression testing and continuous integration.

### Publication

- Initial release under the MIT License.
- Zenodo DOI: https://doi.org/10.5281/zenodo.24817290
