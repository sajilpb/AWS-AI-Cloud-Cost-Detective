# AWS-AI-Cloud-Cost-Detective

# AI Cloud Cost Detective

An AI-powered tool that investigates AWS cloud costs automatically. It scans resources in an AWS Resource Group, detects cost issues like over-provisioning and misconfigurations, and provides actionable suggestions with fixes.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React (Vite + TypeScript + Tailwind) |
| Backend | Python (FastAPI) |
| Auth | Custom JWT Auth (bcrypt + PyJWT) |
| Cloud Data | AWS CLI |
| Cloud | AWS |
| AI Analysis | Claude API (Anthropic) |
| Database | Amazon RDS for PostgreSQL |
| Live Updates | FastAPI WebSocket |

## Architecture

```
                              ┌──────────────┐
                              │     USER     │
                              └──────┬───────┘
                                     │
                                     ▼
                           ┌───────────────────┐
                           │  REACT FRONTEND   │
                           └────────┬──────────┘
                                    :
                                    : Login / Signup
                                    ▼
                           ┌───────────────────┐
                           │  PYTHON BACKEND   │
                           │    (FastAPI)      │
                           │                   │
                           │  · Custom JWT Auth│
                           └───┬───────┬───┬───┘
                               :       :   :
                ┌──────────────┘       :   └──────────────┐
                :                      :                  :
                ▼                      ▼                  ▼
         ┌─────────────┐     ┌──────────────┐    ┌──────────────┐
         │   AWS CLI   │     │   FASTAPI    │    │   CLAUDE     │
         │             │     │  WEBSOCKET   │    │    API       │
         │ resourcegrp │     │  (Progress)  │    │ (Anthropic)  │
         │ tagging-api │     └──────┬───────┘    │ Cost Analysis│
         └──────┬──────┘            :            └──────┬───────┘
                :                   : Live updates      :
                ▼                   ▼                   :
         ┌─────────────┐   ┌───────────────┐            :
         │     AWS     │   │    REACT      │            :
         │ (Resource   │   │  (Progress    │            :
         │   Group)    │   │   Tracker)    │            :
         └─────────────┘   └───────────────┘            :
                                                        ▼
                                                 ┌──────────────┐
                                                 │  AMAZON RDS  │
                                                 │ (PostgreSQL) │
                                                 │  (Managed)   │
                                                 │              │
                                                 │ · users      │
                                                 │ · analyses   │
                                                 └──────┬───────┘
                                                        :
                                                        : Stored results
                                                        ▼
                                                 ┌───────────────┐
                                                 │    REACT      │
                                                 │ (Final Report │
                                                 │  + Suggestions│
                                                 │  + Fixes)     │
                                                 └───────────────┘
```

## Request Flow

```
①  User ─·─·─► React ─·─·─► FastAPI Auth ─·─·─► JWT (Amazon RDS PostgreSQL)

②  User selects Resource Group ─·─·─► Python Backend

③  Python ─·─·─► AWS CLI ─·─·─► Fetches all resources in Resource Group

④  Python ─·─·─► FastAPI WebSocket ─·─·─► React (live progress)

⑤  Python ─·─·─► Claude API ─·─·─► Cost analysis

⑥  Python ─·─·─► Amazon RDS PostgreSQL ─·─·─► Stores analysis history

⑦  React ◄·─·─·─ Final report with suggestions & fixes
```

## What It Detects

- **Over-provisioned resources** — EC2 instances, RDS databases, or Elastic Beanstalk/ECS services sized larger than needed
- **Unused resources** — Orphaned EBS volumes, unattached Elastic IPs, idle load balancers
- **Misconfigurations** — Wrong pricing tiers, missing auto-shutdown schedules, no reserved instances/savings plans
- **Storage & logging costs** — Excessive CloudWatch log retention, no lifecycle policies on S3 buckets

## Prerequisites

- AWS CLI installed and configured (`aws configure`)
- An active AWS account with at least one tagged Resource Group
- An Amazon RDS for PostgreSQL instance
- An Anthropic API key (Claude)
- Python 3.10+
- Node.js 18+

## How to Run

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # fill in your credentials
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## How It Works

1. User signs up / logs in via custom JWT auth (credentials stored in Amazon RDS PostgreSQL)
2. Selects an AWS Resource Group to analyze
3. Python backend fetches all resources using the AWS CLI
4. Live progress is streamed to the UI via FastAPI WebSocket
5. Resource data is sent to the Claude API (Anthropic) for cost analysis
6. Analysis results are stored in Amazon RDS PostgreSQL
7. Final report with cost breakdown, suggestions, and fix commands is displayed
