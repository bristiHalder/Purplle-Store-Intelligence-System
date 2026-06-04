# Purplle Store Intelligence System

A complete AI-driven retail analytics platform that analyzes CCTV video feeds to deliver real-time business insights. Developed for the Purplle Tech Challenge 2026.

## Features

- **Computer Vision Pipeline**: Leverages YOLOv8 combined with ByteTrack for accurate person detection and multi-object tracking.
- **Event Streaming**: A FastAPI-powered backend capable of ingesting high-volume JSONL event streams.
- **Real-Time Analytics Engine**:
  - Store Footfall & Occupancy Monitoring
  - Zone-Level Dwell Time Analysis
  - Conversion Funnels (Entry → Browse → Queue → Purchase)
  - Queue Management & Abandonment Detection
- **Operational Anomaly Detection**: Automated alerting for dead zones, sudden queue surges, and unusual customer sessions.
- **POS Correlation**: Links video-based analytics with actual point-of-sale transaction data to compute true conversion rates.
- **Live Dashboard**: A visually rich, dark-themed React (Vite) interface featuring real-time WebSocket updates, spatial heatmaps, and a glassmorphism-inspired design.

## Tech Stack

- **Backend**: FastAPI, SQLite, Pydantic, WebSockets
- **Computer Vision**: Ultralytics (YOLOv8), Supervision, OpenCV, NumPy
- **Frontend**: React, Vite, Recharts, Framer Motion, Lucide Icons
- **Infrastructure**: Docker, Docker Compose

## Getting Started

### Prerequisites
- Docker and Docker Compose must be installed on your machine.

### Quick Start (Demo Mode)

The project ships with a pre-populated database built from the included sample event logs and POS transaction records.

1. Clone this repository
2. Launch the services using Docker Compose:
   ```bash
   docker-compose up --build
   ```
3. Access the Dashboard:
   - Open [http://localhost:5173](http://localhost:5173) in your browser.

4. Explore the Backend API:
   - Swagger UI is available at [http://localhost:8000/docs](http://localhost:8000/docs)

### Repository Structure
- `/backend`: Houses the FastAPI service, Analytics Engine, Anomaly Detector, and the SQLite database.
- `/dashboard`: Contains the Vite + React frontend dashboard application.
- `/cv_pipeline`: Includes the YOLOv8 + ByteTrack computer vision module (serves as an architecture mock for raw video processing).
