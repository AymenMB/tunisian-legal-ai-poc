# ⚠️ ACTION URGENTE - MODIFIER LE MOT DE PASSE DATABASE

## 📝 ÉTAPE FINALE AVANT DÉMARRAGE

### 1. Aller sur Supabase
https://supabase.com/dashboard/project/pcdfnmbmxqwxfyjoiudo/settings/database

### 2. Noter votre **Database Password**
C'est le mot de passe que vous avez créé lors de la création du projet Supabase.

**Si vous l'avez oublié**, cliquez sur **"Reset database password"** et notez le nouveau.

### 3. Modifier `backend/.env`
Ouvrir le fichier **backend/.env** et remplacer :

```env
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.pcdfnmbmxqwxfyjoiudo.supabase.co:5432/postgres
```

Par (remplacez `VOTRE_MOT_DE_PASSE_ICI`) :

```env
DATABASE_URL=postgresql://postgres:VOTRE_MOT_DE_PASSE_ICI@db.pcdfnmbmxqwxfyjoiudo.supabase.co:5432/postgres
```

**Exemple :**
Si votre mot de passe est `SuperMotDePasse123!`, la ligne devient :
```env
DATABASE_URL=postgresql://postgres:SuperMotDePasse123!@db.pcdfnmbmxqwxfyjoiudo.supabase.co:5432/postgres
```

### 4. Sauvegarder le fichier `.env`

---

## 🚀 PUIS DÉMARRER LE BACKEND

```powershell
cd "d:\cycleing\5eme\nlp\avocat code de la route v1\traffic-quiz-app\backend"
.\venv\Scripts\Activate.ps1
python database.py
python main.py
```

**✅ Si tout marche, vous verrez :**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

---

## ✅ RÉSUMÉ DE CE QUI A ÉTÉ FAIT

### Frontend (déjà prêt) ✅
- `.env.local` créé avec vos credentials Supabase
- Tous les composants installés (shadcn/ui)
- Pages : Landing, Login, Register, Dashboard

### Backend ✅
- Toutes les dépendances installées (`pip install -r requirements.txt`)
- `.env` créé avec :
  - ✅ Supabase URL
  - ✅ Supabase anon key
  - ✅ Supabase JWT secret
  - ⚠️ Database URL (manque juste votre mot de passe)
  - ✅ Gemini API key (déjà configuré)
  - ✅ Qdrant (déjà configuré)

### Ce qu'il reste à faire :
1. ⚠️ **Remplacer `[YOUR-PASSWORD]` dans `backend/.env`**
2. ✅ Démarrer le backend (`python database.py` puis `python main.py`)
3. ✅ Tester l'application sur http://localhost:3000

---

## 🎉 C'est presque fini !

Après avoir modifié le mot de passe, vous aurez une application complète :
- ✅ Frontend Next.js avec RTL Arabic
- ✅ Backend FastAPI avec AI (Gemini)
- ✅ Base de données PostgreSQL (Supabase)
- ✅ Système de login/register
- ✅ Questions générées par IA
- ✅ Suivi de progression avec XP

**Bon courage ! 🚀**
