# Dispute Resolution Agent Engine

An automated multimodal AI agent built with FastAPI, LangGraph, and Google Gemini Vision. The engine parses receipt evidence, extracts line items, compares claims against extracted data, and routes decisions (Auto-Approve, Auto-Reject, or Human Review).

## Features
- Multimodal Receipt Parsing (Gemini Vision)
- LangGraph State Machine Orchestration
- FastAPI REST API with UploadFile support
- Interactive Swagger UI at /docs

## Dataset

This project utilizes the **SROIE Dataset v2** (Scanned Receipts OCR and Information Extraction) for evaluation and sample testing.

- **Source**: [Kaggle - SROIE Dataset v2](https://www.kaggle.com/datasets/urbikn/sroie-datasetv2)
- **Description**: Contains scanned receipt images alongside ground-truth text annotations for merchant names, dates, and transaction totals.
