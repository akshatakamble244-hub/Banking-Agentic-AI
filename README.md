\# Banking Agentic AI



An AI-powered banking assistant built using Python, FastAPI, Streamlit, MySQL, Google Gemini, LangGraph and RAG.



\## Project Overview



Banking Agentic AI is an intelligent banking analytics and policy assistant designed to help bank employees access banking information through natural-language questions.



The application combines banking data analytics, AI-powered question answering and document retrieval.



\## Key Features



\- Banking account analytics

\- Account balance and account status summaries

\- Incoming and outgoing transaction analysis

\- Monthly cash-flow reports

\- Branch business-volume comparison

\- Loan application analytics

\- AI-powered banking assistant

\- Banking policy search using RAG

\- Interactive Streamlit dashboard

\- REST APIs using FastAPI



\## Technologies Used



| Technology | Purpose |

|---|---|

| Python | Core programming |

| FastAPI | Backend API |

| Streamlit | Interactive dashboard |

| MySQL | Database |

| Google Gemini | AI language model |

| LangChain | LLM integration |

| LangGraph | Agent workflow |

| ChromaDB | Vector database |

| RAG | Policy document retrieval |

| Pandas | Data analysis |

| Plotly | Data visualization |



\## AI Agent Workflow



The AI assistant uses LangGraph to classify questions into three categories:



1\. \*\*Analytics:\*\* Retrieves account, transaction and loan information using analytics tools.

2\. \*\*Policy:\*\* Searches banking policy documents using RAG and ChromaDB.

3\. \*\*General:\*\* Handles greetings and general assistant questions.



\## RAG Implementation



The application uses Retrieval-Augmented Generation to answer banking policy questions.



1\. Loads policy documents in Markdown format.

2\. Splits documents into smaller text chunks.

3\. Generates embeddings using Google Gemini.

4\. Stores embeddings in ChromaDB.

5\. Retrieves relevant policy information.

6\. Generates an answer using Gemini.



\## Project Structure



```text

Banking-Agent/

â”œâ”€â”€ app/

â”‚   â”œâ”€â”€ agent/

â”‚   â”‚   â”œâ”€â”€ graph.py

â”‚   â”‚   â””â”€â”€ tools.py

â”‚   â”œâ”€â”€ api/

â”‚   â”‚   â””â”€â”€ main.py

â”‚   â”œâ”€â”€ rag/

â”‚   â”‚   â””â”€â”€ vector\_store.py

â”‚   â”œâ”€â”€ services/

â”‚   â”‚   â””â”€â”€ analytics.py

â”‚   â”œâ”€â”€ config.py

â”‚   â””â”€â”€ db.py

â”œâ”€â”€ data/

â”‚   â””â”€â”€ policies/

â”œâ”€â”€ mcp\_server/

â”œâ”€â”€ ui/

â”‚   â””â”€â”€ streamlit\_app.py

â”œâ”€â”€ requirements.txt

â”œâ”€â”€ .gitignore

â””â”€â”€ README.md

```



\## Installation



\### 1. Clone Repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd Banking-Agent

```



\### 2. Create Virtual Environment



```bash

python -m venv .venv

```



Activate:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



\### 3. Install Dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure Environment Variables



Create a `.env` file in the project root.



```env

DATABASE\_URL=mysql+pymysql://YOUR\_DB\_USER:YOUR\_DB\_PASSWORD@localhost:3306/banking\_db

GEMINI\_API\_KEY=YOUR\_GEMINI\_API\_KEY

LLM\_MODEL=YOUR\_SUPPORTED\_GEMINI\_CHAT\_MODEL

EMBEDDING\_MODEL=models/gemini-embedding-001

API\_URL=http://localhost:8000

```



Do not upload your `.env` file or API keys to GitHub.



\### 5. Build RAG Index



```bash

python -m app.rag.vector\_store

```



\### 6. Run FastAPI Backend



```bash

python -m uvicorn app.api.main:app --reload

```



API documentation:



http://127.0.0.1:8000/docs



\### 7. Run Streamlit Dashboard



Open another terminal:



```bash

streamlit run ui/streamlit\_app.py

```



Dashboard:



http://localhost:8501



\## API Endpoints



| Method | Endpoint |

|---|---|

| GET | `/analytics/accounts` |

| GET | `/analytics/accounts/{account\_id}` |

| GET | `/analytics/cash-flow` |

| GET | `/analytics/cash-flow/monthly` |

| GET | `/analytics/branch-revenue` |

| GET | `/analytics/loans` |

| GET | `/analytics/loans/by-branch` |

| GET | `/reports/date-range` |

| POST | `/chat` |

| POST | `/rag/rebuild` |



\## Security and Limitations



\- API keys and database credentials are stored locally in `.env`.

\- Use synthetic or test banking data only.

\- This project is for learning and demonstration purposes.

\- AI-generated answers should be verified before operational use.

\- Branch business volume is not actual bank revenue.



\## Future Improvements



\- Authentication and role-based access control

\- Improved API security

\- Audit logging

\- Automated testing

\- Extended MCP integration

\- Deployment support



\## Author



\*\*Akshata Kamble\*\*



GitHub: https://github.com/akshatakamble244-hub



\---



\*\*Banking Agentic AI â€“ AI-powered banking analytics and policy assistant.\*\*
