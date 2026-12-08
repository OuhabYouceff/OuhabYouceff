<div align="center">

<h1>Youcef Ouhab</h1>

<b>AI engineer · entrepreneur · Tunis 🇹🇳</b>

<p>I build AI agents that do real work for real businesses.<br>They take reservations, answer the phone and do the bookkeeping.</p>

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/youcef-ouhab/)
[![Portfolio](https://img.shields.io/badge/Portfolio-000000?style=flat-square&logo=vercel&logoColor=white)](https://www.youcef-ouhab.com)
[![Email](https://img.shields.io/badge/Email-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:ouhab.youceff@gmail.com)
[![Instagram](https://img.shields.io/badge/Instagram-E4405F?style=flat-square&logo=instagram&logoColor=white)](https://www.instagram.com/youcef_ouhab/)

</div>

---

## Right now

I'm an AI engineer at **[TechGods](https://techgods.ai)**. I work on two products that restaurants and accountants in Québec use every day. I own the work from start to finish: prompts and tool calling, the backend, the database migrations and the release to production.

### 🍽️ [QuickMessage](https://quickmessage.ai): an AI host for restaurants

It answers guests 24/7 by text, web chat and phone, in Québec French. It books, changes and cancels reservations in the restaurant's own system (OpenTable or our internal one). It answers menu and allergen questions from the restaurant's own documents. When a person should take over, it hands the conversation to the staff. It's live in more than 10 restaurants.

`FastAPI` `PostgreSQL` `Redis` `Qdrant` `Twilio` `LLM tool calling` `RAG`

### 📞 Real-time voice agent (R&D)

This is a phone hostess that has to sound like someone from Québec City, not a call center. The hard part is speed: on a phone call, every pause feels long.

- Speech-to-text, the LLM and text-to-speech stream end to end over a Twilio call (Pipecat + Cartesia).
- The same open model (Qwen) is called on several providers at once and the first answer wins. That got rid of most of the 3 to 7 second spikes.
- A date layer turns "ce vendredi-ci", "l'autre samedi" or "le 4" into the right day before the model sees it. It also knows when the restaurant is closed.
- A short opener ("Bien sûr, …") starts playing while the rest of the answer is still being generated.
- I stress-test it against a deliberately absurd simulated caller who talks in heavy Québécois slang over restaurant noise.

### 🧾 [QuickNumbers](https://quicknumbers.ai): bookkeeping without the typing

It reads supplier invoices and receipts (vendor, amounts, GST/QST), catches duplicates and sends them to the accounting software. It also brings in bank transactions and the invoices that arrive by email, so the accountants don't have to type anything.

`FastAPI` `React` `PostgreSQL` `Background workers` `Zoho Books API` `Plaid`

---

## Side projects

### 🪐 [Rocky](https://github.com/OuhabYouceff/Rocky-Interplanetary-Survival-Guide-Martian-Map): plan a walk on Mars that always keeps a safe way home

*NASA Space Apps Challenge 2026: Interplanetary Survival Guide*

Apollo crews followed a walk-back rule: they always had to be able to walk home on what was left in the backpack. Rocky turns that rule into a map of Curiosity's boxwork region on Mount Sharp. For every 3 m square, the map shows how much suit time would be left after walking home from there.

- Dijkstra over 1.1 million squares, run in a Web Worker
- An exact Held–Karp route optimiser
- A Monte Carlo of 10,000 walks
- A radiation-shelter model checked against Curiosity's own detector

`React` `TypeScript` `Three.js` `NASA / USGS data`

---

## How I work

- **I measure before I tune.** I track latency in milliseconds per turn. "Feels faster" doesn't count.
- **Chatting with a bot isn't testing it.** I check the tool call and the row in the database, not only whether the reply sounded right.
- **Small commits, green CI and a rollback plan** before anything goes to production.

---

## Stack

**AI**
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![LLM agents](https://img.shields.io/badge/LLM_agents_&_tool_calling-7C3AED?style=flat-square)
![RAG](https://img.shields.io/badge/RAG-0052CC?style=flat-square)
![Anthropic API](https://img.shields.io/badge/Anthropic_API-CC785C?style=flat-square&logo=anthropic&logoColor=white)
![OpenAI API](https://img.shields.io/badge/OpenAI_API-412991?style=flat-square&logo=openai&logoColor=white)
![OpenRouter](https://img.shields.io/badge/OpenRouter-6566F1?style=flat-square)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=flat-square&logo=langchain&logoColor=white)
![Qdrant](https://img.shields.io/badge/Qdrant-DC244C?style=flat-square)
![Hugging Face](https://img.shields.io/badge/Hugging_Face-FFD21E?style=flat-square&logo=huggingface&logoColor=black)

**Voice & messaging**
![Pipecat](https://img.shields.io/badge/Pipecat-111111?style=flat-square)
![Cartesia](https://img.shields.io/badge/Cartesia-111111?style=flat-square)
![ElevenLabs](https://img.shields.io/badge/ElevenLabs-000000?style=flat-square&logo=elevenlabs&logoColor=white)
![Twilio](https://img.shields.io/badge/Twilio-F22F46?style=flat-square&logo=twilio&logoColor=white)

**Backend**
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy_+_Alembic-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-339933?style=flat-square&logo=nodedotjs&logoColor=white)

**Frontend & mobile**
![React](https://img.shields.io/badge/React-61DAFB?style=flat-square&logo=react&logoColor=black)
![Next.js](https://img.shields.io/badge/Next.js-000000?style=flat-square&logo=nextdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)
![Three.js](https://img.shields.io/badge/Three.js-000000?style=flat-square&logo=threedotjs&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-02569B?style=flat-square&logo=flutter&logoColor=white)

**Infra**
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)
![Railway](https://img.shields.io/badge/Railway-0B0D0E?style=flat-square&logo=railway&logoColor=white)
![Coolify](https://img.shields.io/badge/Coolify-6B16ED?style=flat-square)
![Vercel](https://img.shields.io/badge/Vercel-000000?style=flat-square&logo=vercel&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black)

---

<div align="center">

I work in English and French. Je travaille aussi en français.

> *"I can see the future that I always desired as clear as a glass of water."*

![Visitor Count](https://komarev.com/ghpvc/?username=OuhabYouceff&style=flat-square&color=7F77DD)

</div>
