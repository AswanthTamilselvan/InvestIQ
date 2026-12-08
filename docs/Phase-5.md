\# Phase 5 – React Frontend Development and Integration



\## 1. Phase Overview



Phase 5 focused on developing the InvestIQ frontend using React and Vite and connecting it to the Flask backend APIs developed in Phase 4.



The objective was to provide a user interface through which users can access financial research, interact with the AI research chatbot, and manage a personal stock watchlist.



\## 2. Technology Stack



| Technology | Purpose |

|---|---|

| React.js | Frontend user interface |

| Vite | Frontend development server and production build |

| JavaScript | Frontend application logic |

| CSS | Styling and responsive layouts |

| Axios | HTTP communication with backend APIs |

| Lucide React | Interface icons |

| Flask REST API | Backend integration |



\## 3. Frontend Structure



The frontend is maintained in the `frontend/` directory.



Important files include:



```text

frontend/

├── src/

│   ├── pages/

│   │   ├── Dashboard.jsx

│   │   ├── Research.jsx

│   │   ├── Chat.jsx

│   │   ├── Watchlist.jsx

│   │   └── NotFound.jsx

│   ├── services/

│   │   ├── api.js

│   │   ├── researchService.js

│   │   └── chatService.js

│   ├── components/

│   ├── hooks/

│   ├── context/

│   ├── utils/

│   ├── App.jsx

│   ├── App.css

│   └── index.css

├── package.json

└── vite.config.js

```



\## 4. Implemented Features



\### 4.1 Dashboard



\- Created the main InvestIQ dashboard.

\- Added application navigation and a top navigation area.

\- Added a dark-themed interface with a green accent.

\- Implemented navigation between the available application pages.



\### 4.2 Stock Research



\- Developed the Stock Research page.

\- Allows users to enter a stock symbol, such as `RELIANCE.NS`.

\- Connects to the Flask research API through Axios.

\- Displays the research response returned by the backend.

\- Includes loading and error states.

\- Displays available financial information, validation status, currency information, financial ratios, and the generated research report.



\*\*Backend endpoint:\*\* `POST /api/research`



\### 4.3 AI Research Chat



\- Developed the AI Research Chat page.

\- Allows users to submit financial research questions.

\- Sends questions to the Flask chatbot API.

\- Displays the chatbot response in the conversation interface.

\- Uses a session ID to associate requests with a conversation.

\- Includes loading and error handling.



\*\*Backend endpoint:\*\* `POST /api/chat`



\### 4.4 Watchlist



\- Developed a personal stock watchlist interface.

\- Allows users to add and remove stock symbols.

\- Prevents duplicate entries.

\- Provides validation for stock symbol input.

\- Allows a watchlist stock to be opened directly in Stock Research.

\- Stores watchlist entries in browser local storage.



The local storage key is:



```text

investiq\_watchlist

```



Watchlist data is stored in the user's browser. It is not currently synchronized with a backend account or across devices.



\### 4.5 API Service Layer



Created reusable frontend service modules:



\- `api.js` – Configures the Axios client and backend API base URL.

\- `researchService.js` – Sends stock research requests.

\- `chatService.js` – Sends chatbot messages.



The API base URL can be configured using:



```env

VITE\_API\_BASE\_URL=http://127.0.0.1:5000/api

```



The frontend environment file must not contain private AI provider API keys.



\### 4.6 Responsive Interface



\- Added responsive CSS layouts.

\- Tested the interface at 400px, 768px, and 1440px viewport widths.

\- Checked the mobile navigation and page layouts at the tested sizes.



\## 5. Backend Integration



The frontend communicates with the Flask backend developed in Phase 4.



| Endpoint | Method | Purpose |

|---|---|---|

| `/api/health` | GET | Backend health check |

| `/api/research` | POST | Generate company financial research |

| `/api/chat` | POST | Submit a question to the AI research chatbot |



The Axios client uses the configured API base URL and a 30-second request timeout.



\## 6. Testing and Quality Checks



The following checks were completed during Phase 5:



| Check | Result |

|---|---|

| Backend regression suite | 342 tests passed |

| Frontend ESLint | Passed |

| Vite production build | Passed |

| Frontend viewport checks | Tested at 400px, 768px, and 1440px |

| Dashboard and page navigation | Tested |

| Stock research integration | Tested |

| AI chatbot integration | Tested |

| Watchlist add/remove and duplicate handling | Tested |

| Watchlist local storage persistence | Tested |



\### Frontend lint command



```powershell

cd frontend

npm run lint

```



\### Production build command



```powershell

npm run build

```



The production build completed successfully with 2,273 modules transformed.



\## 7. Running the Application



\### 7.1 Start the backend



Open a PowerShell terminal at the project root:



```powershell

cd C:\\Users\\aswan\\Desktop\\InvestIQ

.\\.venv\\Scripts\\Activate.ps1

python -m backend.run

```



The Flask backend runs at:



```text

http://127.0.0.1:5000

```



\### 7.2 Start the frontend



Open a second terminal:



```powershell

cd C:\\Users\\aswan\\Desktop\\InvestIQ\\frontend

npm run dev

```



The Vite development server normally runs at:



```text

http://localhost:5173

```



\### 7.3 Run frontend checks



```powershell

npm run lint

npm run build

```



\### 7.4 Run backend regression tests



From the project root:



```powershell

python -m pytest -v

```



\## 8. Current Limitations



\- Watchlist entries are stored locally in the browser and are not synchronized across devices.

\- User account-based watchlist storage is not implemented.

\- Settings and Help remain placeholder sections.

\- The availability and completeness of research data depend on the external financial data provider.

\- AI-generated explanations

