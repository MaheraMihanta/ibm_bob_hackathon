# Configuration pour Mode Embedded Qdrant

## 📝 Instructions de Configuration

Créez un fichier `.env` à la racine du projet avec le contenu suivant:

```bash
# Fuzzy RAG Configuration - Mode Embedded

# ========== Qdrant Configuration ==========
# Mode embedded: Qdrant tourne directement dans l'application (pas de serveur séparé)
QDRANT_MODE=embedded
QDRANT_PATH=./qdrant_storage

# ========== LLM Configuration ==========
# Mode mock pour les tests (pas besoin de GPU)
LLM_PROVIDER=mock
LLM_MODEL=llama2:7b
LLM_BASE_URL=http://localhost:11434

# ========== Embedding Configuration ==========
# Utiliser CPU (pas besoin de GPU pour les embeddings)
EMBEDDING_DEVICE=cpu
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# ========== Fuzzy Logic Weights ==========
# Poids des attributs (doivent sommer à 1.0)
WEIGHT_SIMILARITY=0.4
WEIGHT_AUTHORITY=0.25
WEIGHT_FRESHNESS=0.2
WEIGHT_COMPLEXITY=0.15

# Poids des règles (doivent sommer à 1.0)
RULE_WEIGHT_HIGH_SIM_HIGH_AUTH=0.3
RULE_WEIGHT_HIGH_SIM_HIGH_FRESH=0.25
RULE_WEIGHT_MED_SIM_HIGH_AUTH_FRESH=0.2
RULE_WEIGHT_SIMPLE_QUERY_LOW_COMPLEX=0.15
RULE_WEIGHT_LOW_SIM_CAP=0.1
```

## 🚀 Commandes à Exécuter

### 1. Créer le fichier .env

```bash
cat > .env << 'EOF'
QDRANT_MODE=embedded
QDRANT_PATH=./qdrant_storage
LLM_PROVIDER=mock
EMBEDDING_DEVICE=cpu
EOF
```

### 2. Créer le dossier de stockage

```bash
mkdir -p qdrant_storage
```

### 3. Relancer Streamlit

```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

## ✅ Avantages du Mode Embedded

- ✅ **Pas besoin de Docker** - Tout tourne dans le même processus Python
- ✅ **Pas de serveur séparé** - Qdrant est intégré à l'application
- ✅ **Plus simple** - Pas de gestion de containers
- ✅ **Fonctionne dans un container** - Pas de problème Docker-in-Docker
- ✅ **Données persistantes** - Stockées dans `./qdrant_storage`

## 🔍 Vérification

Une fois l'application lancée, vous devriez voir dans les logs:

```
INFO | Using Qdrant in embedded mode at ./qdrant_storage
INFO | Successfully initialized embedded Qdrant
```

## 🆘 Dépannage

Si vous voyez encore des erreurs de connexion:

1. Vérifiez que le fichier `.env` existe: `cat .env`
2. Vérifiez que le dossier existe: `ls -la qdrant_storage/`
3. Vérifiez les permissions: `chmod -R 755 qdrant_storage/`
4. Relancez l'application

## 📊 Différences entre les Modes

| Aspect | Mode Client | Mode Embedded |
|--------|-------------|---------------|
| Serveur séparé | ✅ Oui (Docker) | ❌ Non |
| Configuration | Host + Port | Path local |
| Complexité | Plus complexe | Plus simple |
| Performance | Meilleure | Suffisante |
| Cas d'usage | Production | Développement/Test |