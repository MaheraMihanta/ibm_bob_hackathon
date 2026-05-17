# Guide Complet d'Utilisation - Fuzzy RAG

## 📊 Interprétation des Résultats

### Comprendre les Scores

Votre système affiche **deux rankings côte à côte**:

#### 1. **Vector Ranking (Baseline)** 🎯
- Basé **uniquement** sur la similarité sémantique
- Score entre 0 et 1 (plus élevé = plus similaire)
- Ne considère PAS l'autorité, la fraîcheur ou la complexité

#### 2. **Fuzzy Ranking** 🧠
- Combine **4 attributs**:
  - **Similarity** (similarité vectorielle)
  - **Authority** (fiabilité de la source)
  - **Freshness** (récence du document)
  - **Complexity** (complexité du texte)

### Exemple d'Interprétation

```
#1 - document.pdf
Vector Score: 0.465
Fuzzy Score: 0.465
🏛️ Authority: 0.50
📅 Freshness: 1.00
📊 Complexity: 1.00
```

**Signification:**
- **Vector Score 0.465**: Similarité sémantique moyenne-élevée
- **Fuzzy Score 0.465**: Score final identique (car tous les docs ont même authority/freshness)
- **Authority 0.50**: Source standard (ni officielle, ni brouillon)
- **Freshness 1.00**: Document très récent
- **Complexity 1.00**: Texte complexe/technique

### Quand les Rankings Diffèrent

Les rankings seront **différents** quand:

1. **Documents de sources variées:**
   - Official (authority: 1.0)
   - Approved (authority: 0.8)
   - Draft (authority: 0.3)

2. **Documents de dates différentes:**
   - Récent (freshness: 1.0)
   - 6 mois (freshness: 0.5)
   - 1 an+ (freshness: 0.0)

3. **Requêtes avec préférences:**
   - "Show me official documentation" → Boost authority
   - "What are the latest updates?" → Boost freshness
   - "Explain simply" → Préfère low complexity

---

## 🚀 Utiliser un Vrai LLM (vLLM)

### Option 1: Configuration Simple

**Créez un fichier de configuration:**

```bash
cat > config_vllm.txt << 'EOF'
# Configuration pour vLLM sur AMD MI300
LLM_PROVIDER=vllm
LLM_MODEL=Qwen/Qwen3-4B-Instruct-2507
QDRANT_MODE=embedded
QDRANT_PATH=./qdrant_storage
EMBEDDING_DEVICE=cpu
EOF
```

**Modifiez `src/fuzzy_rag/config.py` pour charger ce fichier:**

```python
# Dans la classe Config, ajoutez:
class Config:
    env_file = "config_vllm.txt"  # Au lieu de .env
```

### Option 2: Modification Directe du Code

**Modifiez `src/fuzzy_rag/config.py`:**

```python
# Ligne 79, changez:
llm_provider: Literal["mock", "vllm", "ollama", "openai"] = Field(
    default="vllm",  # ← Changez de "mock" à "vllm"
    description="LLM provider"
)

# Ligne 83, changez:
llm_model: str = Field(
    default="Qwen/Qwen3-4B-Instruct-2507",  # ← Modèle AMD
    description="LLM model name"
)
```

### Option 3: Variable d'Environnement

```bash
# Avant de lancer Streamlit
export LLM_PROVIDER=vllm
export LLM_MODEL=Qwen/Qwen3-4B-Instruct-2507

streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### Installation de vLLM

```bash
# Installer vLLM pour AMD ROCm
pip install vllm

# Vérifier l'installation
python -c "from vllm import LLM; print('vLLM OK')"
```

### Modèles Recommandés pour AMD MI300

| Modèle | Taille | VRAM | Vitesse | Qualité |
|--------|--------|------|---------|---------|
| Qwen3-4B-Instruct | 4B | ~8GB | Rapide | Bonne |
| Llama-3.1-8B | 8B | ~16GB | Moyenne | Excellente |
| Mistral-7B | 7B | ~14GB | Moyenne | Excellente |

---

## 🎯 Workflow Complet

### 1. Démarrage

```bash
# Créer le dossier de stockage
mkdir -p qdrant_storage

# Lancer l'application
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### 2. Indexation de Documents

1. Allez dans l'onglet **"📤 Upload Documents"**
2. Uploadez vos PDFs/TXT/MD
3. Cliquez sur **"🚀 Index Documents"**
4. Attendez la confirmation

### 3. Recherche et Comparaison

1. Allez dans l'onglet **"🔎 Query & Compare"**
2. Entrez votre question
3. Cochez **"Show Comparison"** pour voir les deux rankings
4. Cochez **"Generate Answer"** pour obtenir une réponse du LLM

### 4. Analyse des Résultats

**Comparez les deux colonnes:**
- **Gauche (Vector)**: Ranking par similarité pure
- **Droite (Fuzzy)**: Ranking avec logique floue

**Vérifiez les règles déclenchées:**
- Cliquez sur **"🔍 Triggered Rules"** sous chaque résultat
- Lisez l'explication de chaque règle

---

## 🧪 Tests Recommandés

### Test 1: Documents Variés

Uploadez:
- Un document officiel (nommé "official_spec.pdf")
- Un brouillon (nommé "draft_notes.txt")
- Un document récent
- Un document ancien

**Requête:** "Show me the official approved documentation"

**Résultat attendu:** Le document officiel devrait être mieux classé en fuzzy ranking.

### Test 2: Préférence de Fraîcheur

**Requête:** "What are the latest updates?"

**Résultat attendu:** Les documents récents devraient être boostés.

### Test 3: Préférence de Simplicité

**Requête:** "Explain this simply for a beginner"

**Résultat attendu:** Les documents avec faible complexité devraient être favorisés.

---

## 🔧 Dépannage

### Problème: "vLLM not installed"

```bash
pip install vllm
```

### Problème: "Out of memory"

Utilisez un modèle plus petit:
```python
LLM_MODEL=Qwen/Qwen3-4B-Instruct-2507  # Au lieu de 8B ou 13B
```

### Problème: "Model loading too slow"

C'est normal! Le chargement initial prend 1-2 minutes. Les générations suivantes sont rapides.

### Problème: "Rankings identiques"

C'est normal si:
- Tous vos documents ont la même authority
- Tous ont la même freshness
- Votre requête ne contient pas de préférences explicites

**Solution:** Uploadez des documents variés ou utilisez des requêtes avec préférences.

---

## 📈 Métriques de Performance

### Latence Typique (AMD MI300)

| Étape | Temps |
|-------|-------|
| Embedding (par doc) | ~50ms |
| Vector Search | ~10-20ms |
| Fuzzy Reranking | ~5-10ms |
| LLM Generation (vLLM) | ~2-5s |
| **Total** | **~3-6s** |

### Avec Mock LLM

| Étape | Temps |
|-------|-------|
| Embedding (par doc) | ~200-500ms (CPU) |
| Vector Search | ~10-20ms |
| Fuzzy Reranking | ~5-10ms |
| Mock Generation | Instant |
| **Total** | **~0.5-1s** |

---

## 🎓 Concepts Clés

### Fuzzy Logic

La logique floue permet de gérer l'incertitude:
- Au lieu de "vrai/faux", on a des degrés (0.0 à 1.0)
- Exemple: "high authority" peut être 0.8 (plutôt élevé) au lieu de juste "oui/non"

### Membership Functions

Définissent comment un attribut appartient à une catégorie:
- **Low**: < 0.3
- **Medium**: 0.3 - 0.7
- **High**: > 0.7

### Fuzzy Rules

Combinent les attributs pour calculer la pertinence:
```
IF similarity is HIGH AND authority is HIGH
THEN relevance is VERY_HIGH
```

### Defuzzification

Convertit les scores flous en score final unique (0.0 à 1.0).

---

## 📚 Ressources

- **Documentation Qdrant:** https://qdrant.tech/documentation/
- **vLLM Documentation:** https://docs.vllm.ai/
- **AMD ROCm:** https://rocm.docs.amd.com/

---

## 🤝 Support

Pour toute question:
1. Vérifiez les logs: `docker-compose logs` ou logs Streamlit
2. Consultez `ENV_SETUP_INSTRUCTIONS.md`
3. Vérifiez la configuration: `cat config_vllm.txt`

---

**Bon test avec votre système Fuzzy RAG! 🚀**