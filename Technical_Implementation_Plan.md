Technical Implementation Plan: Project GEO-Engine
Document Version: 1.0
Date: September 1, 2025
Author: Limen AI Senior Tech Expert
Introduction
This document provides a comprehensive technical blueprint for the design and development of Project GEO-Engine, an AI-assisted content strategy and generation tool. It serves as the single source of truth for the engineering team, translating the product vision and UX/UI specifications into an actionable development plan.
Part 1: Technology Stack & Architecture
1.1 Recommended Technology Stack
The selected stack is optimized for AI-native functionality, scalability, and developer experience.
Frontend: Next.js (React framework)
Backend: FastAPI (Python framework) deployed as Serverless Functions
Database: Supabase (PostgreSQL as a service with integrated authentication)
AI Orchestration: LangChain / LangGraph (within the Python backend)
Task Queue: AWS Simple Queue Service (SQS)
Hosting: Vercel for the frontend; AWS for backend functions and the task queue.
1.2 System Architecture Overview
We will implement a Distributed, Event-Driven Architecture to ensure the application is responsive and scalable. User-facing API calls are handled separately from resource-intensive, background AI tasks.
Architecture Diagram
+----------------+      (1) API Request      +-------------------+      (4) CRUD Ops      +----------------+
|                | ------------------------> |                   | ---------------------> |                |
|     CLIENT     |      (e.g., "Generate")   |   CORE API SERVICE  |                        |    DATABASE    |
| (Next.js App)  |                           | (FastAPI Serverless)| <--------------------  |  (Supabase)    |
|                | <------------------------ |                   |      (7) Store         +-------^--------+
+----------------+      (2) 202 Accepted     +---------+---------+                            (6b) | Fetch Details
                         Response                       |                                         |
                                                        | (3) Publish Job                         |
                                                        v
                                             +-------------------+
                                             |    TASK QUEUE     |
                                             |     (AWS SQS)     |
                                             +---------+---------+
                                                       |
                                                       | (5) Poll for Job
                                                       v
+------------------------+      (6a) Process      +-----------------------+      (6c) Call LLM      +------------------+
|                        | <--------------------- |                       | ----------------------> |                  |
| AI GENERATION SERVICE  |                        |  LANGCHAIN/LANGGRAPH  |                         |  EXTERNAL LLM    |
|   (Python Worker)      | ---------------------> |         LOGIC         | ----------------------> |      (OpenAI)    |
|                        |       (7) Save         |                       |                         |                  |
+------------------------+                        +-----------------------+                         +------------------+



Data Privacy & Security
The architecture is designed with security as a priority. The use of serverless infrastructure reduces the attack surface. All AI processing for the MVP will use enterprise-grade LLM APIs with zero data retention policies (e.g., OpenAI API, Azure OpenAI). The system will be architected to support private, self-hosted, or VPC-hosted LLMs for future enterprise clients.
Part 2: Module Specifications
2.1 Module: Database Schema (Supabase/PostgreSQL)
Purpose: To define the data structure for the application, leveraging Supabase for its PostgreSQL database and built-in authentication.
Schema Definition:
Table: projects
id (uuid, primary key)
user_id (uuid, foreign key to auth.users.id)
name (text, not null)
content_pillars (jsonb, not null)
total_articles_goal (integer, not null)
created_at (timestamptz)
updated_at (timestamptz)
Table: articles
id (uuid, primary key)
project_id (uuid, foreign key to projects.id)
user_id (uuid, foreign key to auth.users.id)
title (text, not null)
pillar (text, not null)
status (varchar, default: 'NOT_STARTED') - Values: NOT_STARTED, GENERATING, PENDING_REVIEW, APPROVED, REJECTED.
draft_content (text, nullable)
created_at (timestamptz)
updated_at (timestamptz)
2.2 Module: Frontend Client (Next.js App)
Purpose: To build the user-facing application as defined in the UX/UI wireframes.
Key Instructions:
Setup: Initialize a Next.js project with TypeScript.
Authentication: Implement login/signup and protected routes using @supabase/supabase-js.
Views:
Dashboard (/): Fetch and display project cards from the API.
Workspace (/projects/[id]): Build the Content Matrix using TanStack Table, with client-side filtering and sorting.
Editor (/articles/[id]): Implement the two-column layout with a Tiptap rich text editor and control panel.
State Management: Use Zustand for global state and TanStack Query for caching server state.
Recommended Libraries:
UI Components: shadcn/ui
Data Fetching: tanstack/react-query
Forms: react-hook-form with zod
Rich Text Editor: tiptap
Data Table: tanstack/react-table
2.3 Module: Core API Service (FastAPI)
Purpose: To provide a stateless, secure API for all synchronous frontend operations.
API Endpoints (Prefix: /api/v1):
GET /projects: Fetches all projects for the authenticated user.
POST /projects: Creates a new project.
GET /projects/{project_id}/articles: Fetches all articles for a given project.
POST /articles/generate-drafts:
Action: Updates article statuses to GENERATING and publishes a job message to SQS for each article ID provided.
Response: Returns 202 Accepted immediately.
PUT /articles/{article_id}/status: Updates an article's status (e.g., to APPROVED).
2.4 Module: AI Generation Service (Python Worker)
Purpose: To be the asynchronous worker for all AI tasks, consuming jobs from SQS.
Key Instructions:
Setup: Create a standalone Python application.
Logic: Implement an infinite loop to poll the SQS queue using boto3.
Job Processing: On receiving a message, fetch full context from the database, execute the required LangChain logic, save the result back to the database, and delete the message from the queue.
Error Handling: Implement robust error handling to update article status to a failed state if generation does not succeed.
Recommended Libraries:
AWS SDK: boto3
AI Orchestration: langchain, langchain-openai
Database Client: supabase-py or SQLAlchemy
Part 3: AI Logic & Instructions
3.1 AI Feature 1: Initial Draft Generation
Feature Goal: To rapidly generate relevant, well-structured first drafts based on user inputs.
Agent Type: Structured Output Generation Chain.
Inputs: project_name, content_pillars, article_title.
Output: A single string containing a complete article in Markdown format.
System Action: Save the Markdown string to the draft_content field and update the article status to PENDING_REVIEW.
3.2 AI Feature 2: AI-Assisted Revision
Feature Goal: To allow users to provide natural language feedback to guide the AI in revising a draft.
Agent Type: Feedback-Driven Revision Chain.
Inputs: original_draft_content, user_feedback, article_title, content_pillars.
Output: A single string containing the full, revised article in Markdown format.
System Action: Replace the previous draft_content with the new version. The status remains PENDING_REVIEW.
