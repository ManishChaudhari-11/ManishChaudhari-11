<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/hero-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Manish Chaudhari. AI engineer. I build agents and RAG systems that run in production.">
</picture>
<br><br>

I'm from Maharashtra, and I work in Ahmedabad as a software development engineer and technical lead. For 3.5+ years I've taken AI systems from first client call to production, in healthcare, recruitment, industrial sales and content.

<a href="https://www.linkedin.com/in/manish-chaudhari-ai"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/linkedin-dark.svg">
  <img src="assets/linkedin-light.svg" width="300" alt="Message me on LinkedIn">
</picture></a>

## Systems I've built

Pick a question. Each one opens a diagram of the system.

<details open>
<summary><sup><sup><sup><sup><sup><sup><sup><sup><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/ask-interviews-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/ask-interviews-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ask-interviews-dark.svg">
  <img src="assets/ask-interviews-light.svg" width="100%" alt="How do you run 250 interviews at once?">
</picture></sup></sup></sup></sup></sup></sup></sup></sup></summary>

An AI recruitment and interview platform. I'm the lead developer, working with a cross-functional team of 12+.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/interviews-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/interviews-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/interviews-dark.svg">
  <img src="assets/interviews-light.svg" width="100%" alt="A candidate talks to the live interview engine, which sends audio and answers to an evaluation service over three queues.">
</picture>
<br><br>

- It has run **35,000+ interviews** for 10,000+ users across 30+ organizations.
- Scoring used to block the interview for 2+ minutes. I moved it into its own service behind three queues, so audio and answers are analyzed in parallel and 250+ interviews can run together.
- The server controls each interview step and saves its state, with proctoring and recording built in.

Built with LangGraph, FastAPI, React, PostgreSQL, Redis, WebSockets, AWS, Docker.

</details>

<details>
<summary><sup><sup><sup><sup><sup><sup><sup><sup><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/ask-sales-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/ask-sales-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ask-sales-dark.svg">
  <img src="assets/ask-sales-light.svg" width="100%" alt="How do you stop a sales agent guessing?">
</picture></sup></sup></sup></sup></sup></sup></sup></sup></summary>

A multilingual agent that helps buyers choose from an industrial catalog of 1,500+ products.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/sales-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/sales-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/sales-dark.svg">
  <img src="assets/sales-light.svg" width="100%" alt="The agent checks whether a question has enough detail. If not it asks for the missing specs. If so it queries the catalog and recommends a product.">
</picture>
<br><br>

- Accuracy rose from 60–75% to **95%+**, validated in user acceptance testing.
- The agent asks for missing specs, such as phase, head and flow rate, before it recommends anything.
- Answers come from a structured product catalog that the agent queries with SQL, so the numbers are looked up and not generated.

Built with SQL agents, tool calling, RAG, semantic chunking, FastAPI, PostgreSQL, OpenAI.

</details>

<details>
<summary><sup><sup><sup><sup><sup><sup><sup><sup><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/ask-agents-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/ask-agents-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ask-agents-dark.svg">
  <img src="assets/ask-agents-light.svg" width="100%" alt="Can a team of agents code overnight?">
</picture></sup></sup></sup></sup></sup></sup></sup></sup></summary>

A scheduled system of seven specialized agents that works through queued development tasks.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/agents-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/agents-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/agents-dark.svg">
  <img src="assets/agents-light.svg" width="100%" alt="Seven agents work in order: analysis, planning, frontend and backend, code review, test writing and test run. A pull request opens at the end.">
</picture>
<br><br>

- Each agent has one job, from analysis and planning through to running the tests.
- Every task gets its own branch, so tasks can't interfere with each other.
- A pull request opens **only after** the review agent approves and the tests pass.

Built with Microsoft Agent Framework, multi-agent orchestration, tool calling, Git.

</details>

<details>
<summary><sup><sup><sup><sup><sup><sup><sup><sup><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/ask-clinical-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/ask-clinical-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ask-clinical-dark.svg">
  <img src="assets/ask-clinical-light.svg" width="100%" alt="How do you chat with medical records safely?">
</picture></sup></sup></sup></sup></sup></sup></sup></sup></summary>

A document pipeline and chat platform for healthcare, with separate portals for doctors and patients.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/clinical-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/clinical-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/clinical-dark.svg">
  <img src="assets/clinical-light.svg" width="100%" alt="Files arrive securely, scans are read, patient data is redacted, the text is indexed, and chat is limited to one patient.">
</picture>
<br><br>

- It processes **100–150 documents a day**, each between 1 and 300 pages.
- Personal and health details are detected and redacted before anything is indexed.
- Search is locked to one patient at a time, so one patient's records stay out of another's chat.

Built with RAG, SuryaOCR, GLiNER, FHIR/HL7, FastAPI, PostgreSQL, Ollama.

</details>

<details>
<summary><sup><sup><sup><sup><sup><sup><sup><sup><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/ask-content-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/ask-content-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ask-content-dark.svg">
  <img src="assets/ask-content-light.svg" width="100%" alt="How do you go from 2 days to 30 drafts a day?">
</picture></sup></sup></sup></sup></sup></sup></sup></sup></summary>

An article system that follows trends, writes drafts and publishes on a schedule.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/content-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/content-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/content-dark.svg">
  <img src="assets/content-light.svg" width="100%" alt="The system finds trends, writes a draft, scores it for SEO, waits for a person to approve it, then publishes.">
</picture>
<br><br>

- Turnaround went from about 2 days an article to **30+ drafts a day**.
- A person approves every article before it goes live.
- I replaced an unreliable LLM formatting step with plain JavaScript, so the output is the same every time.

Built with n8n, OpenAI, Playwright, FastAPI, Storyblok, Notion API, Docker.

</details>

## Projects of my own

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/tokenlens-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/tokenlens-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/tokenlens-dark.svg">
  <img src="assets/tokenlens-light.svg" width="100%" alt="TokenLens. A browser extension that reads any website's design and exports its colors, fonts and spacing for Tailwind, CSS or Figma. Everything stays in your browser. The source is private.">
</picture>
<br><br>

<a href="https://github.com/ManishChaudhari-11/Taskify-React"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/taskify-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/taskify-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/taskify-dark.svg">
  <img src="assets/taskify-light.svg" width="100%" alt="Taskify. A to-do app where you drag tasks between active and completed lists. View the code.">
</picture></a>

## What I work with

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/skills-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/skills-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/skills-dark.svg">
  <img src="assets/skills-light.svg" width="100%" alt="Agents: LangGraph, LangChain, Microsoft Agent Framework, CrewAI, MCP. Models: OpenAI, Claude, Gemini, Ollama, Hugging Face, LoRA. Memory: pgvector, Pinecone, Chroma, FAISS, PostgreSQL, Redis. Quality: RAGAS, Langfuse, Golden test sets, Drift detection. Apps: Python, FastAPI, Django, Flask, React, TypeScript, Java, Spring Boot. Cloud: AWS, Azure, Docker, GitLab CI/CD, n8n, Prefect.">
</picture>

## Experience, education and awards

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/experience-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="assets/experience-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/experience-dark.svg">
  <img src="assets/experience-light.svg" width="100%" alt="September 2023 to now: Software Development Engineer (AI), WeblineIndia. February to September 2023: Project Trainee, WeblineIndia. February to April 2022: Java Developer Intern, R3 Systems India. 2019 to 2023: B.Tech in Computer Engineering, R. C. Patel Institute of Technology, CGPA 8.86. Awards at work: Client Delight in August and March 2026, Performance Excellence in December 2025 and August 2024.">
</picture>
