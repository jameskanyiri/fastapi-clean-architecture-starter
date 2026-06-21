# Architecture

This starter uses a feature-first clean architecture layout.

```text
app/
  core/
    config/                  # environment settings
    data/source/local/        # SQLAlchemy base, database, table bootstrap
    exceptions/               # domain and repository exception types
    providers/                # dependency provider factories
    router/                   # shared router helpers
  features/
    country/
      domain/                 # pure business entities
      application/            # use cases and interfaces
      infrastructure/         # database models, repositories, mappers
      api/                    # FastAPI routes, schemas, dependency wiring
```

Dependency direction:

```text
api -> application -> domain
api -> infrastructure -> application interface
infrastructure -> domain
```

The domain and application layers do not depend on FastAPI or SQLAlchemy.

`app/main.py` is the composition root. It is intentionally allowed to import
the API, application, and infrastructure layers so it can wire concrete
repositories into application services. The route modules declare their
application-service dependency, but they do not import SQLAlchemy repositories
directly.

The boundary tests in `tests/test_architecture_boundaries.py` enforce the
important dependency rules so future features do not accidentally pull framework
or persistence concerns into the inner layers.
