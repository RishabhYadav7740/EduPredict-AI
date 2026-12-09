# EduPredict AI architecture

## System
```mermaid
flowchart LR
  User --> React --> FastAPI
  FastAPI --> Pipeline["Saved regression pipeline"]
  FastAPI --> SQLAlchemy --> Database["SQLite or PostgreSQL"]
  FastAPI --> Shapley["Shapley explanations"]
```

## Training
```mermaid
flowchart LR
  CSV --> Clean --> Split
  Split --> Training --> CV["Cross-validation and tuning"]
  Split --> Validation --> Selection
  CV --> Selection
  Split --> Calibration --> Interval
  Selection --> Interval --> Test["Untouched test evaluation"]
  Test --> Artifacts
```

## Prediction
```mermaid
sequenceDiagram
  participant R as React
  participant A as FastAPI
  participant P as Pipeline
  participant D as Database
  R->>A: POST /predict
  A->>A: Validate named fields
  A->>P: Transform and score
  P-->>A: Clipped continuous score
  A->>A: Compute Shapley contributions and suggestions
  opt Local workspace
    A->>D: Commit linked records atomically
  end
  A-->>R: Score, interval, explanation and timestamp
```

## Database
```mermaid
erDiagram
  STUDENTS ||--o{ ACADEMIC_RECORDS : has
  ACADEMIC_RECORDS ||--o{ PREDICTIONS : produces
  PREDICTIONS ||--o{ RECOMMENDATIONS : suggests
  STUDENTS { 
    string id PK
    string created_at
  }
  ACADEMIC_RECORDS {
    string id PK
    string student_id FK
    json inputs
    string created_at
  }
  PREDICTIONS {
    string id PK
    string record_id FK
    float score
    string category
    json result
    string timestamp
    boolean demo
  }
  RECOMMENDATIONS {
    int id PK
    string prediction_id FK
    string text
    string category
  }
```

## Frontend communication
```mermaid
flowchart LR
  Pages --> Axios --> LocalProxy["Vite or Nginx proxy"]
  Axios --> HostedProxy["Vercel rewrite"]
  LocalProxy --> Routes["FastAPI routes"]
  HostedProxy --> Routes
  Routes --> JSON["JSON or CSV"]
```

## What-if workflow
```mermaid
flowchart LR
  Baseline --> Validate["Validate both profiles and same previous score"]
  Alternative --> Validate
  Validate --> Estimate["Estimate both scores and explanations"]
  Estimate --> Compare["Compare score, contributions and target"]
  Compare --> Save["Persist only on local Save"]
```

## Deployment
```mermaid
flowchart LR
  Git --> Vercel
  Vercel --> Static["Vite static frontend"]
  Vercel --> Function["Python demo API"]
  Git --> Render["Render backend option"]
  Local --> Compose
  Compose --> Nginx --> API --> PostgreSQL
```

