# ⚖️ Tunisian Legal AI System (POC v0) - "Avocat Code de la Route"

> **Note:** This repository contains a **v0 Proof of Concept (POC)** demonstrating a specialized RAG (Retrieval-Augmented Generation) system for Tunisian Traffic Law (*Code de la route*). It serves as a foundational demo for a much larger, multi-agent legal intelligence platform currently in development.

## 🚀 Project Overview

This project aims to democratize access to Tunisian law through Artificial Intelligence. The current version (v0) focuses specifically on traffic regulations, providing an interactive "Virtual Lawyer" capable of answering legal questions in both French and Arabic, integrated into an educational platform with gamification elements.

### 🌟 The Vision (In Development)

The final version of this project is a comprehensive **Tunisian Legal Information System Based on AI**. It is designed as a multi-agent ecosystem:

* **Virtual Law Firm:** A multi-agent RAG system providing contextualized legal answers from various Tunisian legal codes (Status Personnel, Commerce, etc.).
* **Query Router Agent:** An intelligent agent capable of classifying natural language queries and directing them to the appropriate "Specialized Lawyer Agent" with >94% routing accuracy.
* **Strict Legal Grounding:** Responses are generated strictly based on official legal texts to ensure accuracy.
* **Educational Focus:** Designed to help students and the general public understand their rights and laws.

**Advanced Technologies in the Full Vision:**

* Python, PyTorch, OpenCV, NumPy, Pandas
* Albumentations, CatBoost, scikit-learn, CUDA
* Multi-Agent RAG, Vector Databases

---

## 🎯 Features of this v0 (POC)

This repository demonstrates the core capabilities using the **Traffic Law** module:

* **🤖 AI Legal Assistant:** A RAG-powered chatbot that answers questions about traffic violations, fines, and license suspension rules.
* **📚 Bilingual Support:** Handles queries and documents in both **French** and **Arabic**.
* **🧠 Advanced RAG Implementation:**
  * Uses **Gemini** for high-quality embeddings and chat generation.
  * **LangChain** for orchestration.
  * Custom chunking and retrieval strategies for legal texts.
* **🎓 Educational Platform (Web App):**
  * **Quiz System:** Users can test their knowledge of traffic laws.
  * **Gamification:** XP (Experience Points) system and progress tracking.
  * **User Management:** Secure login and registration.
  * **Modern UI:** Built with **Next.js** and **Tailwind CSS**.

## 🛠️ Tech Stack (v0)

* **Backend:** Python, FastAPI (in `traffic-quiz-app`), LangChain, Google Gemini API.
* **Frontend:** Next.js, TypeScript, Tailwind CSS.
* **Data:** Markdown-based legal texts (French & Arabic).
* **Database:** Supabase / SQLite (for user data and progress).

## 📂 Project Structure

* `perfect_rag/`: Core RAG implementation (Chunking, Embedding, VectorDB, Search).
* `traffic-quiz-app/`: Full-stack web application (Next.js Frontend + Python Backend).
* `rag_fr/` & `المخالفات RAG/`: Knowledge base containing Tunisian traffic laws in Markdown format.
* `smart_lawyer_chatbot.py`: Standalone CLI chatbot for testing the RAG pipeline.

## 🚀 Getting Started

### Prerequisites

* Python 3.10+
* Node.js & npm
* Google Gemini API Key

### Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/AymenMB/tunisian-legal-ai-poc.git
   cd tunisian-legal-ai-poc
   ```

2. **Set up the Python Environment:**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r traffic-quiz-app/backend/requirements.txt
   ```

3. **Set up the Frontend:**

   ```bash
   cd traffic-quiz-app/frontend
   npm install
   ```

4. **Environment Variables:**
   Create a `.env` file with your API keys (Gemini, Database URL, etc.).

5. **Run the Application:**
   * Backend: `python traffic-quiz-app/backend/main.py`
   * Frontend: `npm run dev` (inside `traffic-quiz-app/frontend`)

---

*Created by [AymenMB](https://github.com/AymenMB). This project is a demonstration of advanced NLP and RAG techniques applied to the legal domain.*
