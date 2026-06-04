# System Architecture & Design Decisions

## 1. High-Level Architecture

The system is designed with a decoupled, event-driven architecture to handle the high throughput of CCTV processing while maintaining a responsive API and dashboard.

```
[ CCTV Streams ] -> [ CV Pipeline (YOLOv8 + ByteTrack) ]
                                 |
                                 v
                          [ JSONL Events ]
                                 |
                                 v
[ React Dashboard ] <-> [ FastAPI Backend ] <-> [ SQLite Event Store ]
```

## 2. Computer Vision Pipeline (`/cv_pipeline`)

- **Detection**: We chose **YOLOv8** (via Ultralytics) due to its superior balance of speed and accuracy for real-time edge processing.
- **Tracking**: **ByteTrack** (via Roboflow Supervision) is used because it handles occlusions well without relying on heavy re-identification models (DeepSORT), saving compute resources.
- **Zone Management**: We use polygon-based zone triggers to emit standard lifecycle events (`zone_entered`, `zone_exited`).

## 3. Backend & Event Streaming (`/backend`)

- **Framework**: **FastAPI** provides asynchronous capabilities out of the box, essential for handling high-throughput event ingestion and WebSocket broadcasting.
- **Data Store**: We utilize **SQLite** configured in `WAL` (Write-Ahead Logging) mode. It acts as an append-only event store. For a production scale-out, this would be swapped with Kafka + ClickHouse/PostgreSQL, but SQLite provides a zero-dependency, reproducible environment for the hackathon.
- **Data Integrity**: **Pydantic** models enforce strict schema validation on all incoming JSONL events.

## 4. Analytics Engine & Anomaly Detection

- **Stateless Aggregation**: The Analytics Engine queries the event store dynamically to build sessions (Entry -> Exit) and calculate metrics like dwell times and conversion rates.
- **POS Correlation**: By matching store entries/exits and queue completion events with the POS transaction timestamps, we estimate true conversion and basket sizes.
- **Anomaly Detection**: Runs asynchronously to flag operational issues (e.g., a zone receiving 0 footfall over a period, indicating a blocked aisle or camera outage).

## 5. Live Dashboard (`/dashboard`)

- **Vite + React**: Chosen for fast HMR and modern build tooling.
- **Aesthetics**: The UI is designed with a premium dark mode, glassmorphism panels, and dynamic charting (Recharts) to meet the requirement of a "Wow factor". 
- **Real-Time Updates**: Uses WebSockets to stream dashboard summaries directly from the FastAPI backend, updating charts and counters without page refreshes.

## 6. Trade-offs & Future Improvements

- **Video Processing**: Due to the time constraint of the hackathon, the CV pipeline is structured architecturally but the demo relies on the pre-processed `sample_events.jsonl` data. In production, the CV pipeline would run on GPU-enabled edge nodes (e.g., Jetson Orin) emitting events to a central cloud Kafka cluster.
- **Database Scalability**: SQLite is used for simplicity and ease of evaluation. In production, an OLAP database like ClickHouse would be used for sub-second analytics queries on millions of rows.
