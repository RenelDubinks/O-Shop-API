# O'Shop API

API REST de gestion de catalogue e-commerce pour **O'Shop**, développée avec **FastAPI**, validation **Pydantic**, authentification **JWT** et persistance atomique en fichiers **JSON**.

## Fonctionnalités

- **Authentification & Sécurité**
  - Inscription utilisateur (`POST /auth/register`) avec hachage sécurisé des mots de passe.
  - Connexion (`POST /auth/login`) et génération de tokens **JWT** (`Bearer`).
  - Protection des routes d'écriture du catalogue via dépendance FastAPI (`get_current_user`).
- **Gestion du Catalogue (`Products`)**
  - Consultation publique de la liste des produits (`GET /products`) et du détail d'un produit (`GET /products/{product_id}`).
  - Création (`POST /products`), mise à jour partielle (`PATCH /products/{product_id}`) et suppression (`DELETE /products/{product_id}`) réservées aux utilisateurs authentifiés.
- **Persistance JSON atomique**
  - Stockage dans `data/products.json` et `data/users.json` via écriture temporaire + remplacement atomique (`os.replace`) pour éviter la corruption des données.

## Structure du projet

```text
oshop_api/
├── app/
│   ├── auth/
│   │   └── security.py        # Hachage de mots de passe et gestion des JWT
│   ├── core/
│   │   ├── config.py          # Chargement des variables d'environnement et chemins
│   │   └── storage.py         # Lecture/écriture JSON atomique
│   ├── routers/
│   │   ├── auth.py            # Routes /auth (register, login) & get_current_user
│   │   └── products.py        # Routes CRUD /products
│   ├── schemas/
│   │   ├── product.py         # Schémas Pydantic ProductCreate, ProductUpdate, ProductResponse
│   │   └── user.py            # Schémas Pydantic UserCreate, UserResponse, Token
│   └── main.py                # Point d'entrée de l'application FastAPI
├── data/                      # Fichiers JSON de persistance (ignorés par Git)
├── .env.example               # Modèle de configuration
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation et lancement

### 1. Cloner le dépôt et activer un environnement virtuel

```bash
git clone <URL_DE_TON_REPO_GITHUB>
cd oshop_api
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer les variables d'environnement

Copie le fichier d'exemple et renseigne une clé secrète forte :

```bash
cp .env.example .env
```

Contenu attendu dans `.env` :

```env
SECRET_KEY=remplace-par-une-cle-secrete-longue-et-aleatoire
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 4. Démarrer le serveur de développement

```bash
uvicorn app.main:app --reload
```

L'API est accessible sur `http://127.0.0.1:8000` et la documentation interactive Swagger UI sur `http://127.0.0.1:8000/docs`.

## Aperçu des endpoints

| Méthode | Endpoint | Auth requise | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/` | Non | Vérifie que l'API est opérationnelle |
| `POST` | `/auth/register` | Non | Crée un nouveau compte utilisateur |
| `POST` | `/auth/login` | Non | Authentifie l'utilisateur et renvoie un token JWT |
| `GET` | `/products` | Non | Liste tous les produits du catalogue |
| `GET` | `/products/{product_id}` | Non | Récupère un produit par son identifiant |
| `POST` | `/products` | Oui | Ajoute un nouveau produit |
| `PATCH` | `/products/{product_id}` | Oui | Met à jour partiellement un produit |
| `DELETE` | `/products/{product_id}` | Oui | Supprime un produit |

## Évolutions prévues

- Filtres de recherche (`category`, `is_available`, prix min/max) et pagination sur `GET /products`
- Verrouillage concurrentiel sur les opérations d'écriture JSON
- Suite de tests automatisés avec `pytest`