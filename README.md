# PayAssist AI 💳
### Agentic AI-Powered Customer Support System for Digital Payments

<p align="center">

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)
![LangGraph](https://img.shields.io/badge/AI-LangGraph-orange)
![Groq](https://img.shields.io/badge/LLM-Groq-black)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)

</p>

---

## 1. Project Overview

**PayAssist AI** is an Agentic AI-powered customer support web application designed around the digital payments domain.

This project is a self-learning and practical implementation initiative developed to explore, understand and build an end-to-end Agentic AI chatbot. Its central learning objective is to understand how multiple specialized AI agents can work together under the direction of a Supervisor Agent to respond to different kinds of customer queries.

### Why Digital Payments?

Digital payments have become part of everyday life. People use UPI and other online payment methods for shopping, bill payments, money transfers and routine transactions. Although these services are convenient, customers can feel uncertain or anxious when something goes wrong.

Common concerns include:

- A payment fails, but the amount appears to have been deducted.
- A transaction remains pending or its confirmation is delayed.
- A customer suspects an unauthorized transaction, scam or fraud.
- A user needs help understanding payment status or the next steps after a failed transaction.
- Customers have questions about account-related procedures, KYC or payment processes.
- Users are unsure where to find clear and understandable support when a digital payment issue occurs.

PayAssist AI explores how an Agentic AI-based support application can make this type of assistance more organized and accessible. It can retrieve relevant information from a predefined FAQ knowledge base, prepare support tickets for reported problems, route sensitive concerns to an escalation agent and handle general conversation.

The project is focused on **customer support and learning about agentic systems**. It is not a banking application and does not connect to a user's real bank account or payment network.

### Core Learning Objective

The main objective is to understand and implement the key building blocks of an end-to-end Agentic AI chatbot:

1. **Supervisor Agent:** Analyses incoming user queries and decides which specialized agent should handle them.
2. **Knowledge Base (KB) Agent:** Retrieves relevant information from a predefined FAQ knowledge base and uses it to answer factual questions.
3. **Ticket Agent:** Generates a structured support ticket when a user raises an issue that requires further assistance.
4. **Escalation Agent:** Handles sensitive or urgent concerns, such as suspected fraud or unauthorized transactions.
5. **Chitchat Agent:** Handles greetings, acknowledgements and general conversation.

The agents are coordinated through **LangGraph**, while **Groq** provides language-model inference. The application also includes user authentication, conversation storage, ticket management and a React-based web interface.

---

## 2. Key Features

| Feature | Description |
|---|---|
| Multi-Agent Architecture | Four specialized agents coordinated by a Supervisor Agent. |
| Intelligent Query Routing | The Supervisor analyses user queries and selects an appropriate agent. |
| Knowledge Base Support | Answers payment-related questions using FAQ retrieval and RAG. |
| Automatic Ticket Generation | Creates structured support tickets when users report issues. |
| Issue Escalation | Routes sensitive payment-related concerns for escalation handling. |
| Conversational Support | Handles greetings and general conversations. |
| User Registration | Allows a user to register with an email address, name and self-created password. |
| User Login | Provides authenticated access to the application. |
| Conversation History | Stores and retrieves previous chat messages. |
| Conversation Management | Supports listing and deleting conversations through the implemented backend functionality. |
| Ticket Management | Stores support tickets and provides ticket information and status. |
| Persistent Storage | Uses separate SQLite databases for users, conversations and tickets. |
| Agent Decision Insights | Displays agent routing information and decision details in the interface. |

---

## 3. End-to-End System Architecture

PayAssist AI follows a client-server architecture. The React frontend communicates with the FastAPI backend, which connects the authentication layer, LangGraph workflow, specialized agents, RAG components, LLM provider and persistent databases.

### System Architecture Diagram

![PayAssist AI System Architecture](docs/images/payassist-system-architecture.png)

### Overall Application Flow

1. A user interacts with PayAssist AI through the React frontend.
2. The frontend sends the request to the FastAPI backend.
3. The backend validates the request and handles the relevant authentication and session context.
4. The query enters the LangGraph support workflow.
5. The Supervisor Agent analyses the user's intent.
6. The Supervisor routes the query to the appropriate specialized agent.
7. The selected agent processes the request using FAQ retrieval, LLM inference and/or database operations as required.
8. The response is returned to the frontend.
9. Conversation information and generated ticket details are stored in the relevant SQLite database.

### Architecture Components

| Layer | Technology / Component | Responsibility |
|---|---|---|
| Presentation | React + Vite | User interface and customer interaction |
| Backend | FastAPI | REST API endpoints and application logic |
| Authentication | JWT + Argon2 | User authentication and password hashing |
| Orchestration | LangGraph | Multi-agent workflow management |
| Intelligence | Supervisor Agent | Intent analysis and agent selection |
| Knowledge Retrieval | RAG + ChromaDB | FAQ retrieval and semantic search |
| Language Model | Groq | LLM inference |
| Persistence | SQLite | User, conversation and ticket storage |

---

## 4. Multi-Agent Architecture

The core intelligence of PayAssist AI is based on a Supervisor-controlled multi-agent architecture.

Rather than asking one chatbot to handle every type of request, the application separates customer-support responsibilities among specialized agents. The Supervisor Agent acts as the decision-maker: it analyses an incoming message and selects the route that best matches the user's intent.

### Agent Workflow Diagram

![PayAssist AI Supervisor Agent Workflow](docs/images/payassist-agent-workflow.png)

### Agent Responsibilities

| Agent | Responsibility | When It Is Used |
|---|---|---|
| Supervisor Agent | Analyses the query and selects the appropriate agent. | Every incoming customer query. |
| Knowledge Base Agent | Retrieves relevant FAQs and generates context-based answers. | Payment, KYC, account and application-related questions. |
| Ticket Agent | Generates structured customer support tickets. | Issues requiring further assistance or investigation. |
| Escalation Agent | Handles sensitive and urgent customer situations. | Suspected fraud, unauthorized transactions and urgent concerns. |
| Chitchat Agent | Handles general and casual conversation. | Greetings, thanks and acknowledgements. |

### Agent Routing Logic

| Route | Selected Agent | Purpose |
|---|---|---|
| `kb` | Knowledge Base Agent | Retrieves relevant FAQ information. |
| `ticket` | Ticket Agent | Generates a structured support ticket. |
| `escalation` | Escalation Agent | Handles sensitive or urgent issues. |
| `chitchat` | Chitchat Agent | Handles general conversation. |

---

## 5. Retrieval-Augmented Generation (RAG)

PayAssist AI incorporates Retrieval-Augmented Generation (RAG) to provide knowledge-based responses using a predefined FAQ collection.

The knowledge base is maintained in `data/faqs.json` and contains **27 curated FAQs** covering the following categories:

- Account and KYC
- Payments
- Loans
- Application technical issues
- General queries

### RAG Workflow

```mermaid
flowchart TD
    A[Customer Query] --> B[Knowledge Base Agent]
    B --> C[Query Processing]
    C --> D[Retriever]
    D --> E[ChromaDB]
    E --> F[Relevant FAQ Retrieval]
    F --> G[Retrieved Context]
    G --> H[Groq LLM]
    H --> I[Context-Based Response]
    I --> J[Customer]
```

The retriever searches the knowledge base for relevant information and provides the retrieved context to the language model to generate a suitable response. This helps ground factual answers in the available FAQ information.

---

## 6. Authentication and User Management

PayAssist AI provides a registration and login system so that users can access the application through their own accounts.

### User Registration

- A new user provides their name and email address.
- The user creates their own password.
- The password is hashed using Argon2 before it is stored.
- User information is stored in the SQLite user database.

### User Login

- A registered user enters their email address and password.
- The backend verifies the supplied credentials.
- A JWT authentication token is generated after successful authentication.
- Authenticated requests use the token where required by the API.

### Authentication Technologies

| Technology | Purpose |
|---|---|
| PyJWT | JWT token generation and verification |
| pwdlib | Password hashing integration |
| Argon2 | Secure password hashing |
| SQLite | Persistent user information storage |

---

## 7. Database Management

PayAssist AI uses **SQLite** for local persistent data storage. Separate database files are maintained for different application responsibilities.

### Database Structure

| Database File | Purpose | Stored Information |
|---|---|---|
| `payassist_users.db` | User management | User IDs, names, email addresses and password hashes. |
| `payassist_chats.db` | Conversation management | User and assistant messages, session information, routing details and conversation metadata. |
| `payassist_tickets.db` | Ticket management | Ticket IDs, user references, issue details, priorities and ticket statuses. |

### Database Operations

**User Database**
- User registration and user information retrieval.
- Password hash storage.
- Authentication support.

**Chat Database**
- Saving user and assistant messages.
- Retrieving conversation history.
- Listing previous conversations.
- Deleting conversations.

**Ticket Database**
- Creating and storing tickets.
- Retrieving ticket details.
- Listing customer support tickets.
- Maintaining ticket status information.

**Storage note:** During local development, the SQLite database files are stored in the project's `data/` directory. For public deployment, persistent storage must be configured so that application data is retained across restarts and redeployments. The deployment configuration will be documented once finalized.

---

## 8. Technology Stack

### Backend Technologies

| Technology | Purpose |
|---|---|
| Python 3.13 | Core programming language |
| FastAPI | Backend REST API framework |
| LangGraph | Agent workflow orchestration |
| LangChain | LLM integration and prompt management |
| Groq | Language-model inference |
| ChromaDB | Vector database for FAQ retrieval |
| SQLite | Database management |
| PyJWT | Authentication token management |
| pwdlib + Argon2 | Password hashing |
| Uvicorn | ASGI server |

### Frontend Technologies

| Technology | Purpose |
|---|---|
| React 19 | Frontend user interface |
| Vite | Frontend development and build tool |
| JavaScript | Application functionality |
| CSS | User interface styling |
| Lucide React | Interface icons |
| React Markdown | Rendering formatted chatbot responses |

---

## 9. API Reference

The backend is developed using FastAPI and exposes REST API endpoints for authentication, chatbot interaction, conversation management, ticket management and application statistics.

| Method | Endpoint | Description (Function) | Example |
|---|---|---|---|
| GET | `/health` | Checks backend health and availability. | `GET /health` |
| POST | `/auth/register` | Registers a new user account. | `POST /auth/register` with name, email and password JSON |
| POST | `/auth/login` | Authenticates a registered user. | `POST /auth/login` with email and password JSON |
| GET | `/auth/me` | Retrieves the authenticated user's details. | `GET /auth/me` with Bearer token |
| POST | `/chat` | Sends a customer query to the multi-agent workflow. | `POST /chat` with session ID and message |
| GET | `/history/{session_id}` | Retrieves messages associated with a conversation session. | `GET /history/demo-001` |
| GET | `/conversations` | Retrieves the user's conversation list. | `GET /conversations` |
| DELETE | `/conversations/{session_id}` | Deletes a conversation. | `DELETE /conversations/demo-001` |
| GET | `/stats` | Retrieves application statistics. | `GET /stats` |
| GET | `/tickets` | Retrieves support tickets. | `GET /tickets` |
| GET | `/tickets/{ticket_id}` | Retrieves the details of a particular ticket. | `GET /tickets/PAY-YYYYMMDD-XXXXXX` |

**API note:** These are the routes documented for the project. Verify the exact HTTP methods, request fields, authentication requirements and response schemas against the current `backend/app/main.py` before treating this table as a final API contract. Protected endpoints require the appropriate authentication.

### Interactive API Documentation

FastAPI provides interactive API documentation through Swagger UI.

Local documentation:

`http://127.0.0.1:8000/docs`

---

## 10. Project Structure

The project follows a modular structure separating backend logic, agent workflows, RAG components, frontend components, databases and tests.

```text
PayAssist-AI/
│
├── backend/
│   └── app/
│       ├── graph/
│       │   ├── build_graph.py
│       │   ├── supervisor.py
│       │   ├── state.py
│       │   ├── kb_agent.py
│       │   ├── ticket_agent.py
│       │   ├── escalation_agent.py
│       │   └── chitchat_agent.py
│       │
│       ├── rag/
│       │   ├── build_index.py
│       │   └── retriever.py
│       │
│       ├── auth.py
│       ├── auth_store.py
│       ├── chat_store.py
│       ├── ticket_store.py
│       ├── llm_provider.py
│       ├── main.py
│       └── __init__.py
│
├── data/
│   ├── faqs.json
│   ├── payassist_chats.db
│   ├── payassist_tickets.db
│   └── payassist_users.db
│
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── AgentDecisionPanel.jsx
│   │   │   ├── ChatPanel.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   └── TicketPanel.jsx
│   │   ├── api.js
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── tests/
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

---

## 11. Security and Configuration

PayAssist AI uses environment variables to keep sensitive configuration values separate from application source code.

### Environment Configuration

The root `.env` file is used to configure:

- LLM provider.
- Groq API key.
- Groq model.
- JWT secret key.

Example configuration:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
JWT_SECRET_KEY=your_secure_secret_key
```

### Security Measures

1. **Password Hashing:** Passwords are hashed using Argon2 rather than stored as plain text.
2. **JWT Authentication:** Authentication tokens identify users and authorize protected requests.
3. **Environment Variables:** API keys and secret configuration values are maintained outside source code.
4. **Database Separation:** User, chat and ticket information are stored in separate SQLite databases.
5. **Git Protection:** `.gitignore` excludes sensitive environment configuration from version control.

**Important scope limitation:** PayAssist AI is a customer-support learning prototype, not a payment-processing gateway. It does not directly access bank accounts, execute UPI transactions, verify live bank balances or retrieve real-time bank transaction records. Users should not enter real banking passwords, OTPs, PINs or other sensitive payment credentials.

---

## 12. Getting Started

Follow these steps to run PayAssist AI locally.

### Prerequisites

- Python 3.13
- Node.js and npm
- Git
- Groq API key

### Step 1: Clone the Repository

```bash
git clone https://github.com/Shravanii125/PayAssist-AI.git
cd PayAssist-AI
```

### Step 2: Create a Python Virtual Environment

```powershell
py -3.13 -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Step 3: Install Backend Dependencies

Run from the project root:

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your own Groq API key and a securely generated JWT secret. Never upload your actual `.env` file to GitHub.

### Step 5: Start the Backend

Run from the project root:

```powershell
python -m uvicorn app.main:app --reload --app-dir backend --host 127.0.0.1 --port 8000
```

Backend URL:

`http://127.0.0.1:8000`

Swagger documentation:

`http://127.0.0.1:8000/docs`

### Step 6: Start the Frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the application:

`http://127.0.0.1:5173`

Ensure that the frontend API configuration points to the running backend.

---

## 13. Application Demonstration

### Project Video

**Video demonstration: Coming soon.**

After recording the final walkthrough, add a thumbnail image at `docs/images/video-thumbnail.png` and replace the placeholder below with the YouTube or other video URL:

```markdown
[![PayAssist AI Demo](docs/images/video-thumbnail.png)](YOUR_VIDEO_URL)
```

The final demonstration will cover:

- User registration and login.
- Application dashboard.
- AI-powered customer support.
- Knowledge Base Agent.
- Ticket generation.
- Escalation handling.
- Chitchat functionality.
- Ticket management.
- Conversation history.

*The video thumbnail and video link will be added after recording the final demonstration.*

### Sample Queries

| Customer Query | Expected Agent | Expected Functionality |
|---|---|---|
| How can I check my UPI payment status? | Knowledge Base | Retrieves relevant FAQ information. |
| My payment failed but the amount was deducted. | Ticket | Generates a support ticket. |
| Someone made an unauthorized transaction from my account. | Escalation | Handles a sensitive payment-related concern. |
| Hello, how are you? | Chitchat | Generates a friendly conversational response. |
| How long does KYC verification take? | Knowledge Base | Retrieves account and KYC information. |

---

## 14. Future Enhancements

The following are realistic improvements that can extend the project:

- [ ] Deploy the frontend and backend for public access.
- [ ] Configure reliable persistent storage for deployed user, chat and ticket data.
- [ ] Expand the FAQ knowledge base with more payment-related scenarios.
- [ ] Evaluate and improve Supervisor routing accuracy with a test dataset.
- [ ] Introduce a human-in-the-loop process for escalated cases.
- [ ] Add automated tests for API endpoints and agent workflows.
- [ ] Improve application logging, error handling and monitoring.
- [ ] Add response streaming for a more interactive chatbot experience.

---

## 15. Project Information

| Field | Details |
|---|---|
| Project Name | PayAssist AI |
| Project Type | Self-Learning & Implementation Project |
| Domain | Artificial Intelligence, Data Science & Digital Payments |
| Primary Focus | End-to-End Agentic AI Chatbot Development |
| Developed By | Shravani Kadam |
| GitHub Repository | [PayAssist AI](https://github.com/Shravanii125/PayAssist-AI) |
| GitHub Profile | [@Shravanii125](https://github.com/Shravanii125) |

---

## 16. Acknowledgement

PayAssist AI was developed as a self-learning initiative to explore and practically implement the concepts of Agentic AI, multi-agent orchestration, Retrieval-Augmented Generation, Large Language Models and full-stack application development.

The project was inspired by the architecture and learning experience gained from studying an End-to-End Agentic Customer Support System. That reference helped build an understanding of supervisor-based routing, specialized agents and workflow orchestration.

PayAssist AI is an independent implementation developed around the digital payment support domain. It applies those learnings through its own application structure, support scenarios, authentication, conversation management and ticket-storage functionality.

Building this project provided an opportunity to understand how AI frameworks, language models, retrieval systems, backend APIs, databases and frontend technologies can be integrated into a functional end-to-end application.

---

## License

License information to be added.
