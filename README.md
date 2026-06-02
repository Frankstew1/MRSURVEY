# SurveyBot Enterprise

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![CI](https://github.com/your-org/surveybot-enterprise/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/surveybot-enterprise/actions)

Enterprise-grade autonomous browser automation platform for intelligent survey completion.

SurveyBot Enterprise combines Playwright-based web automation with AI-powered reasoning, computer vision, adaptive learning, and distributed task execution to navigate and complete surveys across multiple platforms without human intervention. It supports Google Forms, Typeform, Qualtrics, SurveyMonkey, Jotform, Microsoft Forms, LimeSurvey, and any generic HTML form.

## Key Features

- **Multi-platform adapter system** — Google Forms, Typeform, Qualtrics, SurveyMonkey, Jotform, Microsoft Forms, LimeSurvey, and generic HTML forms with automatic platform detection.
- **AI-powered reasoning** — question intent classification, persona-based answer generation, sentiment detection, and multi-provider LLM support (OpenAI, Anthropic, Ollama, Google, HuggingFace, NVIDIA).
- **Computer vision** — OpenCV-based element detection (buttons, sliders, star ratings, checkboxes, dropzones), multi-engine OCR (EasyOCR, Tesseract, PaddleOCR), and multimodal page understanding.
- **Adaptive learning engine** — strategy effectiveness tracking per platform, persona optimisation from session outcomes, and platform-level aggregated insights.
- **Distributed task execution** — Celery-backed worker pool for parallel survey processing, screenshot analysis, embedding generation, and session analysis.
- **Event-driven core** — async pub/sub event bus decouples all components and enables straightforward plugin integration.
- **Plugin system** — lifecycle hooks at every stage (session, page, question, submit, error) for custom logging, transformation, analytics, and more.
- **Resilience** — configurable retry with exponential backoff + jitter, automatic recovery strategies (refresh, back/forward, DOM stabilise), checkpoint/restore for long-running sessions, and DOM selector self-healing.
- **Full observability** — structured JSON logging (structlog), distributed tracing (OpenTelemetry), Prometheus metrics, and pre-configured Grafana/Loki/Tempo stacks.
- **REST API + WebSockets** — FastAPI-based API with JWT authentication, real-time session event streaming, and interactive Swagger/ReDoc documentation.
- **Container-native** — multi-stage Docker builds, Docker Compose for local development, Helm chart for Kubernetes deployment.

## Architecture Overview

The platform is organised into layered modules: an API layer (FastAPI with WebSockets and JWT auth) fronts an orchestration layer (RuntimeController, SessionManager, EventBus) that drives a core automation layer (Playwright browser pool, DOM graph engine, selector engine with self-healing). A platform adapter layer abstracts per-survey-site logic, while intelligence (AI providers, semantic engine, persona engine), vision (OpenCV, OCR, multimodal reasoner), memory (vector store, knowledge engine, adaptive learning), and persistence (async SQLAlchemy + pgvector) modules provide supporting capabilities. Distributed execution via Celery/Redis and full observability (structlog, OpenTelemetry, Prometheus) complete the stack.

## Quick Start

```bash
# Clone the repository
git clone https://github.com/your-org/surveybot-enterprise.git
cd surveybot-enterprise

# Start all services with Docker Compose
docker compose up -d

# Verify the API is running
curl http://localhost:8000/healthz
# → {"status":"ok"}

# Create a survey session
curl -X POST http://localhost:8000/sessions \
  -H "Content-Type: application/json" \
  -d '{"survey_url": "https://docs.google.com/forms/d/e/.../viewform"}'
```

## Project Structure

```
surveybot-enterprise/
├── surveybot/
│   ├── __init__.py
│   ├── adapters/              # Platform-specific survey adapters
│   │   ├── base.py            # AbstractSurveyAdapter, Platform, AdapterMetadata
│   │   ├── registry.py        # AdapterRegistry with auto-detection
│   │   ├── google_forms.py
│   │   ├── typeform.py
│   │   ├── qualtrics.py
│   │   ├── survey_monkey.py
│   │   ├── jotform.py
│   │   ├── microsoft_forms.py
│   │   ├── lime_survey.py
│   │   └── generic.py
│   ├── ai/                    # AI / LLM integration
│   │   ├── engine.py          # SemanticEngine
│   │   ├── persona.py         # PersonaEngine, PersonaProfile
│   │   ├── types.py           # Intent, Sentiment, DemographicType, QA
│   │   ├── multilingual.py
│   │   └── providers/         # OpenAI, Anthropic, Ollama, Google, etc.
│   ├── api/                   # FastAPI application
│   │   ├── main.py            # App factory, lifespan, middleware
│   │   ├── dependencies.py    # DI wiring
│   │   └── routers/           # sessions, adapters, workflows, health, auth
│   ├── config/                # Configuration (Pydantic settings + YAML)
│   │   ├── settings.py        # SurveyBotSettings hierarchy
│   │   └── loader.py
│   ├── core/                  # Core runtime
│   │   ├── abstractions.py    # ABCs and Protocols
│   │   ├── session.py         # SessionManager, RuntimeController
│   │   ├── events.py          # EventBus, domain events
│   │   ├── state.py           # RuntimeState
│   │   ├── models.py          # Pydantic domain models
│   │   ├── browser.py         # BrowserManager, ContextManager, PageManager
│   │   └── retry.py           # RetryEngine, CheckpointManager, RecoveryStrategy
│   ├── distributed/           # Celery task queue
│   │   ├── celery_app.py      # Celery app factory
│   │   └── workers.py         # Task definitions
│   ├── dom/                   # DOM analysis
│   │   ├── graph.py           # DOMGraphEngine, DOMTree
│   │   ├── selectors.py       # SelectorEngine, SelectorHealer
│   │   ├── tracking.py        # MutationTracker
│   │   └── accessibility.py   # AccessibilityParser
│   ├── memory/                # Long-term memory
│   │   ├── embeddings.py      # EmbeddingEngine
│   │   ├── vector.py          # VectorStore, PGVectorStore
│   │   ├── knowledge.py       # KnowledgeEngine
│   │   └── learning.py        # AdaptiveLearningEngine
│   ├── persistence/           # Data persistence
│   │   ├── database.py        # DatabaseManager (async SQLAlchemy)
│   │   ├── models.py          # ORM models
│   │   └── repositories.py    # Repository pattern
│   ├── plugins/               # Plugin system
│   │   └── base.py            # BasePlugin, PluginContext, PluginLoader
│   ├── telemetry/             # Observability
│   │   ├── logging.py         # structlog configuration
│   │   ├── metrics.py         # Prometheus MetricsCollector
│   │   └── tracing.py         # OpenTelemetry TraceManager
│   ├── vision/                # Computer vision
│   │   ├── engine.py          # VisionEngine (OpenCV)
│   │   ├── ocr.py             # OCREngine (EasyOCR/Tesseract/PaddleOCR)
│   │   └── multimodal.py      # MultimodalReasoner
│   ├── tests/                 # Test suite
│   │   ├── conftest.py
│   │   ├── test_adapters.py
│   │   ├── test_ai.py
│   │   ├── test_api.py
│   │   ├── test_core_session.py
│   │   ├── test_core_events.py
│   │   ├── test_core_retry.py
│   │   ├── test_core_browser.py
│   │   ├── test_dom.py
│   │   ├── test_persistence.py
│   │   └── test_vision.py
│   └── docs/                  # Documentation
│       ├── ARCHITECTURE.md
│       ├── DEPLOYMENT.md
│       ├── API.md
│       ├── PLUGIN_SDK.md
│       └── ADAPTER_SDK.md
├── configs/                   # External configuration
│   ├── surveybot.yaml
│   ├── prometheus.yml
│   ├── grafana-datasources.yml
│   ├── grafana-dashboards/
│   ├── loki-config.yml
│   ├── otel-collector-config.yml
│   └── tempo-config.yml
├── helm/surveybot/            # Helm chart
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
│       ├── deployment-api.yaml
│       ├── deployment-worker.yaml
│       ├── hpa.yaml
│       ├── ingress.yaml
│       ├── service.yaml
│       ├── configmap.yaml
│       ├── secrets.yaml
│       ├── _helpers.tpl
│       └── NOTES.txt
├── k8s/                       # Minimal K8s manifests
├── .github/workflows/         # CI/CD pipelines
│   ├── ci.yml
│   ├── docker.yml
│   └── deploy.yml
├── Dockerfile                 # Multi-stage API image
├── Dockerfile.worker          # Worker image
├── docker-compose.yml         # Full stack with monitoring
├── pyproject.toml             # Package metadata and tooling config
└── README.md
```

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome. Please open an issue or pull request on GitHub. See the [contributing guidelines](CONTRIBUTING.md) for details.
