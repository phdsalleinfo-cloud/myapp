## Centre de copie - Application Flask

Application web Flask + MySQL pour la gestion du centre de copie (administrateur et enseignants).

### Prérequis
- Python 3.10+
- MySQL 8+
- Pip

### Configuration (env)
Copiez `.env.example` vers `.env` et renseignez:
- `SECRET_KEY`: clé secrète Flask
- `DATABASE_URI`: ex: `mysql+pymysql://user:password@localhost:3306/centre_copie`
- `UPLOAD_FOLDER`: dossier de stockage (par défaut `instance/uploads`)
- `MAX_CONTENT_LENGTH_MB`: taille max de fichier (Mo), ex: 25
- `SOCKETIO_MESSAGE_QUEUE`: optionnel (Redis) pour Socket.IO en multi-process

### Installation
1. Créez et activez un venv
2. Installez les dépendances:
```bash
pip install -r requirements.txt
```
3. Base de données (au choix):
   - Seed SQL rapide:
```bash
mysql -u <user> -p <database_name> < scripts/schema.sql
```
   - OU via migrations Alembic:
```bash
flask --app app:create_app db init
flask --app app:create_app db migrate -m "init"
flask --app app:create_app db upgrade
```
4. Lancer:
```bash
python run.py
```

### Connexion
- Admin seed: `admin@example.com` / `Password123!`
- Vous pouvez ajouter des enseignants via l'interface admin.

### Fonctionnalités
- Authentification avec rôles (admin/teacher)
- Interfaces dédiées (admin/enseignant)
- Upload sécurisé (extension, taille, nom de fichier unique)
- Notifications en temps réel (Socket.IO)
- Tableau de bord avec graphiques (Chart.js)
- Export Excel/PDF des impressions
- Recherche/filtrage + pagination

### Utilisation
- Admin: gestion des enseignants, périphériques, impressions, exports
- Enseignant: soumission d'impression, suivi en temps réel, historique

### Dépannage
- Problème MySQL: vérifiez `DATABASE_URI` et droits
- Upload refusé: extensions autorisées `.pdf,.doc,.docx,.xls,.xlsx` et taille max 25 Mo
- Socket.IO en dev: le serveur `run.py` active WebSocket (eventlet). Ouvrez le port 5000.
- Migrations: si erreurs de schéma, utilisez le seed SQL puis reprenez les migrations ultérieurement

### Tests
```bash
pytest -q
```

### Structure
- `app/` code de l'application (blueprints, modèles, templates)
- `scripts/schema.sql` création BDD + données de test
- `tests/` tests basiques
