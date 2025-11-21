# 🚗 Traffic Quiz App - تطبيق اختبار قانون المرور

Application de quiz gamifiée pour apprendre le code de la route tunisien avec IA.

## 🎯 Features

- ✅ **Quiz QCM** générés automatiquement par IA (Gemini)
- ✅ **4 catégories** : Infractions, Délits, Suspension permis, Crimes
- ✅ **Système XP & Levels** avec progression gamifiée
- ✅ **3 niveaux de difficulté** : Facile, Moyen, Difficile
- ✅ **Authentication** sécurisée avec Supabase
- ✅ **Dashboard** avec statistiques détaillées
- ✅ **Support RTL** complet pour l'arabe
- ✅ **Responsive** mobile/desktop

## 🏗️ Architecture

```
traffic-quiz-app/
├── frontend/          # Next.js 14 + TypeScript + Tailwind
├── backend/           # FastAPI + SQLAlchemy + PostgreSQL
└── shared/            # Types partagés
```

## 🚀 Stack Technique

### Frontend
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS + shadcn/ui
- Framer Motion
- React Hook Form + Zod
- Supabase Client

### Backend
- FastAPI
- SQLAlchemy + PostgreSQL
- Gemini AI (génération questions)
- Perfect RAG (existant)

### Database
- Supabase (PostgreSQL + Auth + Realtime)
- Qdrant (Vector DB pour RAG)

## 📦 Installation

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL (via Supabase)

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

## 🔑 Environment Variables

### Frontend (.env.local)
```
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_ANON_KEY=
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Backend (.env)
```
SUPABASE_URL=
SUPABASE_KEY=
DATABASE_URL=
GOOGLE_API_KEY=
QDRANT_URL=
QDRANT_API_KEY=
```

## 👨‍💻 Development

```bash
# Frontend
cd frontend
npm run dev          # Dev server
npm run build        # Production build
npm run lint         # Lint check

# Backend
cd backend
uvicorn main:app --reload --port 8000
```

## 📱 Pages

- `/` - Landing page
- `/login` - Authentication
- `/register` - Inscription
- `/dashboard` - Dashboard utilisateur
- `/quiz/[category]` - Interface quiz
- `/progress` - Statistiques détaillées
- `/profile` - Profil utilisateur

## 🎨 Design System

- **Primary Color**: Indigo (gamification)
- **Accent**: Purple/Pink
- **RTL Support**: Full right-to-left
- **Responsive**: Mobile-first approach
- **Animations**: Framer Motion micro-interactions

## 📊 Database Schema

See `backend/database/schema.sql` for complete schema.

## 🤖 AI Features

1. **Question Generation**: Gemini génère QCM contextuelles
2. **Smart Feedback**: Explications personnalisées
3. **Adaptive Difficulty**: Questions s'adaptent au niveau
4. **Progress Analysis**: IA analyse points faibles

## 🌐 Deployment

- **Frontend**: Vercel (gratuit)
- **Backend**: Render.com (gratuit)
- **Database**: Supabase (gratuit)

## 📄 License

MIT

## 👥 Contributors

Votre équipe
