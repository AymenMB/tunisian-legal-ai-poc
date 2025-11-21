# 🎯 ACTIONS À FAIRE MAINTENANT

## ✅ TOUT EST PRÊT ! Voici les 3 étapes simples :

### ÉTAPE 1 : Créer compte Supabase (5 min) 🔐

1. Aller sur **https://supabase.com**
2. Créer un compte (gratuit)
3. Créer un nouveau projet :
   - Nom : `traffic-quiz`
   - Mot de passe : **NOTEZ-LE !**
   - Région : Europe West
4. Attendre 2-3 minutes que le projet soit prêt

### ÉTAPE 2 : Copier vos credentials Supabase 📋

Une fois le projet créé, aller dans **Settings** → **API** :

**Vous avez besoin de 4 choses :**

1. **Project URL** (Settings → API)
   ```
   https://XXXXXX.supabase.co
   ```

2. **anon public key** (Settings → API)
   ```
   eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.XXXXXX...
   ```

3. **JWT Secret** (Settings → API)
   ```
   votre-super-secret-jwt-token...
   ```

4. **Database URL** (Settings → Database → Connection string → URI)
   ```
   postgresql://postgres:VOTRE_PASSWORD@db.XXXXXX.supabase.co:5432/postgres
   ```
   ⚠️ Remplacez `[YOUR-PASSWORD]` par votre mot de passe !

### ÉTAPE 3 : Mettre à jour les fichiers de configuration 📝

#### A. Backend : Modifier `backend/.env`

Ouvrir le fichier et remplacer ces 4 lignes :

```env
DATABASE_URL=postgresql://postgres:VOTRE_PASSWORD@db.XXXXXX.supabase.co:5432/postgres
SUPABASE_URL=https://XXXXXX.supabase.co
SUPABASE_KEY=votre_anon_key
SUPABASE_JWT_SECRET=votre_jwt_secret
```

**⚠️ NE TOUCHEZ PAS aux autres lignes (Gemini et Qdrant sont déjà configurés) !**

#### B. Frontend : Créer `frontend/.env.local`

Créer ce fichier avec ce contenu :

```env
NEXT_PUBLIC_SUPABASE_URL=https://XXXXXX.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=votre_anon_key
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 🚀 DÉMARRER L'APPLICATION

### Terminal 1 : Backend

```powershell
cd "d:\cycleing\5eme\nlp\avocat code de la route v1\traffic-quiz-app\backend"
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
python database.py
python main.py
```

**✅ Backend : http://localhost:8000**

### Terminal 2 : Frontend (déjà en cours)

```powershell
cd "d:\cycleing\5eme\nlp\avocat code de la route v1\traffic-quiz-app\frontend"
npm run dev
```

**✅ Frontend : http://localhost:3000**

---

## 🧪 TESTER

1. Aller sur http://localhost:3000
2. Cliquer sur "إنشاء حساب مجاني"
3. Créer un compte
4. Vous devriez voir le Dashboard !

---

## 📁 STRUCTURE FINALE

```
traffic-quiz-app/
├── frontend/          ✅ COMPLET
│   ├── app/
│   │   ├── page.tsx           ✅ Landing page
│   │   ├── login/page.tsx     ✅ Login
│   │   ├── register/page.tsx  ✅ Register
│   │   └── dashboard/page.tsx ✅ Dashboard
│   └── .env.local     ⚠️ À CRÉER
│
├── backend/           ✅ COMPLET
│   ├── main.py        ✅ API principale
│   ├── config.py      ✅ Configuration
│   ├── models.py      ✅ Base de données
│   ├── database.py    ✅ Connexion DB
│   ├── auth_utils.py  ✅ JWT/Passwords
│   ├── question_generator.py ✅ Gemini AI
│   ├── routers/
│   │   ├── auth.py    ✅ Login/Register
│   │   ├── quiz.py    ✅ Quiz logic
│   │   └── progress.py ✅ Stats
│   └── .env           ⚠️ À MODIFIER
│
└── SETUP_GUIDE.md     ✅ Guide détaillé
```

---

## ❓ PROBLÈME ?

Si erreur, vérifiez :
- ✅ Credentials Supabase corrects dans `.env`
- ✅ Backend tourne sur port 8000
- ✅ Frontend tourne sur port 3000
- ✅ Python venv activé

**Voir SETUP_GUIDE.md pour aide détaillée !**

---

## 🎉 C'EST TOUT !

Suivez ces 3 étapes et votre app sera fonctionnelle en 10 minutes !

**Questions ? Demandez-moi ! 🚀**
