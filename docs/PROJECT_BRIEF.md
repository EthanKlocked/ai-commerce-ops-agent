# AI Commerce Ops Agent - Prototype Brief

## 1. Purpose

This prototype is a short learning and interview-prep project for the AIRS Medical AX Engineer and Enhans Backend Engineer interviews.

The goal is to build a small but explainable backend/AI system that connects commerce operation data, graph relationships, document search, and agent workflows. The project should help demonstrate practical understanding of:

- Central Data Layer
- MCP Server
- Multi Agent / Agentic Workflow
- Graph DB / Ontology
- OLAP-style analysis
- Stream or real-time event processing
- AI Native Workspace / operational workflow automation

## 2. Core Concept

Build a mini "AI Commerce Ops Agent" that helps an internal operations team understand and respond to commerce issues.

Example user request:

> "Analyze this customer's refund risk, summarize related orders and issues, and suggest the next operator action."

The system combines:

- PostgreSQL for structured commerce data
- Neo4j for customer-product-order-issue relationship graph
- Vector search for runbooks and support documents
- FastAPI backend APIs
- LangGraph agent workflow
- MCP server tools for agent-accessible operations
- SSE or WebSocket for real-time operational events
- DuckDB for lightweight OLAP-style analysis

## 3. Target Interview Fit

### AIRS Medical AX Engineer

Use this project to discuss:

- How to design a Central Data Layer for AI agents
- How agents can use company data and internal tools safely
- How MCP tools can expose backend capabilities to AI workflows
- How workflow usage logs can become a simple AI Flywheel
- How an AI Native Workspace differs from a chatbot

### Enhans Backend Engineer

Use this project to discuss:

- Commerce OS backend design
- Multi Agent system architecture
- Graph DB and ontology modeling
- Data normalization and processing workflows
- Real-time event handling with SSE/WebSocket
- Backend API design around AI and data-heavy systems

## 4. MVP Scope

### Must Build

1. Structured commerce data
   - Customers
   - Products
   - Orders
   - Payments
   - Refunds
   - Support tickets

2. PostgreSQL schema and seed data
   - Enough sample data to support meaningful queries
   - Include edge cases such as repeated refunds, high-value orders, and unresolved tickets

3. Neo4j graph model
   - Customer -> Order
   - Order -> Product
   - Customer -> SupportTicket
   - SupportTicket -> IssueType
   - Product -> Category

4. MCP server
   - Tool: get_customer_profile
   - Tool: search_orders
   - Tool: get_refund_history
   - Tool: query_related_graph
   - Tool: search_runbook
   - Tool: create_operator_recommendation

5. LangGraph workflow
   - Intent classification
   - Structured DB lookup
   - Graph relationship lookup
   - Runbook/vector search
   - Risk and issue synthesis
   - Recommended next action

6. FastAPI app
   - POST /agent/analyze-customer
   - GET /events
   - POST /events/refund-request

7. Real-time event flow
   - Emit a new refund request event through SSE or WebSocket
   - Agent creates a short recommended response or operator checklist

### Nice To Have

- DuckDB analysis layer for daily refund rate, high-risk products, and issue trend queries
- Simple frontend page for operator chat and event feed
- Agent usage logging table
- Feedback button: accepted/rejected recommendation
- Basic permission model for tool access

## 5. Suggested Tech Stack

Recommended stack:

- Python
- FastAPI
- PostgreSQL
- Neo4j
- LangGraph
- MCP Python SDK
- Chroma or FAISS for local vector search
- DuckDB
- SSE first, WebSocket only if time remains

Why this stack:

- FastAPI matches existing experience and Enhans requirements
- PostgreSQL matches both job descriptions
- Neo4j directly covers Graph DB / Ontology gap
- LangGraph directly covers Multi Agent / Agentic Workflow
- MCP directly covers AIRS Medical AX requirements
- DuckDB gives a lightweight OLAP story without needing Databricks/Snowflake
- SSE is simpler than WebSocket but still demonstrates stream/event handling

## 6. Data Model

### PostgreSQL Tables

- customers
  - id
  - name
  - segment
  - created_at
  - lifetime_value

- products
  - id
  - name
  - category
  - price

- orders
  - id
  - customer_id
  - status
  - total_amount
  - ordered_at

- order_items
  - id
  - order_id
  - product_id
  - quantity
  - unit_price

- payments
  - id
  - order_id
  - method
  - amount
  - status
  - paid_at

- refunds
  - id
  - order_id
  - amount
  - reason
  - status
  - requested_at

- support_tickets
  - id
  - customer_id
  - order_id
  - issue_type
  - status
  - content
  - created_at

- agent_logs
  - id
  - user_query
  - tools_used
  - answer
  - feedback
  - created_at

### Neo4j Nodes

- Customer
- Order
- Product
- Category
- SupportTicket
- IssueType

### Neo4j Relationships

- Customer PLACED Order
- Order CONTAINS Product
- Product BELONGS_TO Category
- Customer OPENED SupportTicket
- SupportTicket ABOUT Order
- SupportTicket HAS_ISSUE IssueType

## 7. Agent Workflow

LangGraph flow:

1. Receive user query
2. Extract customer/order identifiers
3. Fetch structured profile from PostgreSQL
4. Query graph relationships from Neo4j
5. Search related runbook entries from vector DB
6. Calculate simple risk signals
   - refund count
   - unresolved ticket count
   - high-value order
   - repeated issue type
7. Generate operator summary
8. Recommend next action
9. Save agent log
10. Optionally wait for user feedback

## 8. Example Demo Scenarios

### Scenario 1: Refund Risk Analysis

Input:

> "Customer C-1003 requested another refund. Check risk and suggest next action."

Expected output:

- Customer summary
- Recent orders
- Refund history
- Related support tickets
- Graph-based relationship hints
- Relevant runbook policy
- Recommended operator action

### Scenario 2: Product Issue Pattern

Input:

> "Are refund issues around product P-2002 connected to a specific issue type?"

Expected output:

- Related customers and tickets
- Issue type clustering through graph query
- Refund trend through OLAP query
- Suggested investigation path

### Scenario 3: Real-time Event

Action:

> Send POST /events/refund-request

Expected behavior:

- Event appears in SSE stream
- Agent generates a short action checklist
- Result is saved to agent_logs

## 9. Learning Goals

After building this prototype, be able to explain:

- Why OLAP, Vector DB, and Graph DB solve different parts of the same AI workspace problem
- How MCP differs from a normal REST API
- How to keep agent tool use observable and safe
- How graph modeling helps with relationship-heavy business workflows
- How real-time events can trigger AI-assisted operations
- How feedback and usage logs can become a simple Flywheel

## 10. Interview Talking Points

### Central Data Layer

"I built a small prototype where structured commerce data stayed in PostgreSQL, relationship-heavy data was projected into Neo4j, and runbook documents were indexed into a vector store. The agent did not rely on one database; it selected tools depending on the question."

### MCP

"I used MCP as a tool boundary for the agent. Instead of letting the LLM access the database directly, I exposed specific tools such as customer lookup, refund history, graph relationship search, and runbook search."

### Graph DB / Ontology

"I modeled customers, orders, products, tickets, and issue types as graph nodes. This made it easier to explain indirect relationships, such as repeated product issues across multiple customers."

### AI Flywheel

"Every agent recommendation was logged with the original query, tools used, answer, and feedback. That log can later be used to improve prompts, identify missing tools, and create evaluation datasets."

### Stream Processing

"I added a lightweight SSE event feed for refund-request events. In a production system, this could evolve into Kafka, Kinesis, or another event streaming platform."

## 11. Build Order

1. Create FastAPI skeleton
2. Add PostgreSQL schema and seed data
3. Add Neo4j docker service and graph seed script
4. Add runbook markdown files and vector indexing
5. Implement MCP tools
6. Implement LangGraph workflow
7. Add API endpoints
8. Add SSE event stream
9. Add agent logging
10. Write README with architecture and demo commands

## 12. Timeboxed Plan

### 2-hour version

- FastAPI
- PostgreSQL schema
- Fake MCP-like tools as Python functions
- LangGraph workflow
- One demo query

### 1-day version

- Add Neo4j
- Add actual MCP server
- Add vector runbook search
- Add SSE events
- Add README and architecture diagram

### 2-day version

- Add DuckDB OLAP layer
- Add small frontend
- Add feedback logging
- Add more realistic seed data
- Add tests for tool functions

## 13. Definition of Done

The prototype is done when:

- One command can start local services
- Seed data can be loaded
- A natural-language customer analysis request returns a useful answer
- The answer combines PostgreSQL, Neo4j, and runbook search
- An event can trigger an agent-generated recommendation
- README explains architecture and interview talking points

