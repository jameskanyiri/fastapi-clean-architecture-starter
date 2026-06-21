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
