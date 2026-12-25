<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/hero-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Manish Chaudhari. AI engineer. I build agents and RAG systems that run in production.">
</picture>
<br><br>

I'm from Maharashtra, and I work in Ahmedabad as a software development engineer and technical lead. For 3.5+ years I've taken AI systems from first client call to production, in healthcare, recruitment, industrial sales and content.

The city runs the way my systems do: one hub in the middle, and every building with its own job.

**[Message me on LinkedIn](https://www.linkedin.com/in/manish-chaudhari-ai)**

## Walk into a building

Each question opens a system I've built at work. Watch the dots to see the work move.

<details open>
<summary><img src="assets/icon-interviews.svg" width="52" align="middle" alt=""> <b>How do you run 250 interviews at once?</b></summary>
<br>

An AI recruitment and interview platform. I'm the lead developer, working with a cross-functional team of 12+.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/interviews-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/interviews-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/interviews-dark.svg">
  <img src="assets/interviews-light.svg" width="100%" alt="A candidate talks to the live interview engine, which sends audio and answers to an evaluation service over three queues.">
</picture>
<br>

- It has run **35,000+ interviews** for 10,000+ users across 30+ organizations.
- Scoring used to block the interview for 2+ minutes. I moved it into its own service behind three queues, so audio and answers are analyzed in parallel and 250+ interviews can run together.
- The server controls each interview step and saves its state, with proctoring and recording built in.

Built with LangGraph, FastAPI, React, PostgreSQL, Redis, WebSockets, AWS, Docker.

</details>

<details>
<summary><img src="assets/icon-sales.svg" width="52" align="middle" alt=""> <b>How do you stop a sales agent guessing?</b></summary>
<br>

A multilingual agent that helps buyers choose from an industrial catalog of 1,500+ products.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/sales-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/sales-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/sales-dark.svg">
  <img src="assets/sales-light.svg" width="100%" alt="The agent checks whether a question has enough detail. If not it asks for the missing specs. If so it queries the catalog and recommends a product.">
</picture>
<br>

- Accuracy rose from 60–75% to **95%+**, validated in user acceptance testing.
- The agent asks for missing specs, such as phase, head and flow rate, before it recommends anything.
- Answers come from a structured product catalog that the agent queries with SQL, so the numbers are looked up and not generated.

Built with SQL agents, tool calling, RAG, semantic chunking, FastAPI, PostgreSQL, OpenAI.

</details>

<details>
<summary><img src="assets/icon-agents.svg" width="52" align="middle" alt=""> <b>Can a team of agents code overnight?</b></summary>
<br>

A scheduled system of seven specialized agents that works through queued development tasks.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/agents-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/agents-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/agents-dark.svg">
  <img src="assets/agents-light.svg" width="100%" alt="Seven agents work in order: analysis, planning, frontend and backend, code review, test writing and test run. A pull request opens at the end.">
</picture>
<br>

- Each agent has one job, from analysis and planning through to running the tests.
- Every task gets its own branch, so tasks can't interfere with each other.
- A pull request opens **only after** the review agent approves and the tests pass.

Built with Microsoft Agent Framework, multi-agent orchestration, tool calling, Git.

</details>

<details>
<summary><img src="assets/icon-clinical.svg" width="52" align="middle" alt=""> <b>How do you chat with medical records safely?</b></summary>
<br>

A document pipeline and chat platform for healthcare, with separate portals for doctors and patients.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/clinical-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/clinical-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/clinical-dark.svg">
  <img src="assets/clinical-light.svg" width="100%" alt="Files arrive securely, scans are read, patient data is redacted, the text is indexed, and chat is limited to one patient.">
</picture>
<br>

- It processes **100–150 documents a day**, each between 1 and 300 pages.
- Personal and health details are detected and redacted before indexing, with 80–90% coverage.
- Search is locked to one patient at a time, so one patient's records stay out of another's chat.

Built with RAG, SuryaOCR, GLiNER, FHIR/HL7, FastAPI, PostgreSQL, Ollama.

</details>

<details>
<summary><img src="assets/icon-content.svg" width="52" align="middle" alt=""> <b>How do you go from 2 days to 30 drafts a day?</b></summary>
<br>

An article system that follows trends, writes drafts and publishes on a schedule.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/content-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/content-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/content-dark.svg">
  <img src="assets/content-light.svg" width="100%" alt="The system finds trends, writes a draft, scores it for SEO, waits for a person to approve it, then publishes.">
</picture>
<br>

- Turnaround went from about 2 days an article to **30+ drafts a day**.
- A person approves every article before it goes live.
- I replaced an unreliable LLM formatting step with plain JavaScript, so the output is the same every time.

Built with n8n, OpenAI, Playwright, FastAPI, Storyblok, Notion API, Docker.

</details>

## Projects of my own

**TokenLens** is a browser extension that reads any website's design and exports its colors, fonts and spacing for Tailwind, CSS or Figma. Everything runs in the browser, so page data never leaves your machine. The source is private.

**[Taskify](https://github.com/ManishChaudhari-11/Taskify-React)** is a to-do app where you drag tasks between active and completed lists.

## What I work with

<picture>
  <source media="(max-width: 600px)" srcset="assets/skills-mobile.svg">
  <img src="assets/skills.svg" width="100%" alt="Agents: LangGraph, LangChain, MCP, CrewAI, Microsoft Agent Framework. Models: OpenAI, Claude, Gemini, Ollama, Hugging Face, LoRA. Memory: pgvector, Pinecone, Chroma, FAISS, PostgreSQL, Redis. Quality: RAGAS, Langfuse, golden test sets, drift detection. Apps: Python, FastAPI, Django, React, TypeScript, Spring Boot. Cloud: AWS, Azure, Docker, GitLab CI/CD, n8n, Prefect.">
</picture>
<br><br>

<details>
<summary><b>Experience, education and awards</b></summary>
<br>

| When | What |
| --- | --- |
| Sep 2023 to now | Software Development Engineer (AI), WeblineIndia |
| Feb 2023 to Sep 2023 | Project Trainee, WeblineIndia |
| Feb 2022 to Apr 2022 | Java Developer Intern, R3 Systems India |
| 2019 to 2023 | B.Tech in Computer Engineering, R. C. Patel Institute of Technology, CGPA 8.86 |

Awards at work: Client Delight (August and March 2026) and Performance Excellence (December 2025 and August 2024).

</details>
