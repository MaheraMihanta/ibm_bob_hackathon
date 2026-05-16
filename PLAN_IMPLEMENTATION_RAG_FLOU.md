# Plan d'implémentation - RAG à logique floue pour IBM Bob Hackathon

Date : 2026-05-16

## 1. Verdict de faisabilité

Le projet est réalisable en version proof-of-concept pour le hackathon, à condition de réduire le périmètre initial à un MVP robuste :

- Faisable pour la démo : RAG classique + reranking par logique floue explicable + interface de test + métriques comparant le ranking vectoriel seul au ranking hybride.
- Risqué pour le hackathon : apprentissage automatique des règles floues, fuzzy c-means complet, soft-querying multi-vecteurs avancé, fine-tuning de LLM et observabilité production complète.
- Recommandation : livrer d'abord un système simple, mesurable et extensible, puis présenter les briques avancées comme roadmap scientifique.

Le meilleur angle pour le hackathon est : **un RAG explicable qui montre pourquoi un document est choisi, pas seulement qu'il est proche vectoriellement**. Cela donne une vraie valeur métier : traçabilité, contrôle des compromis entre similarité, fraîcheur, autorité et complexité, et meilleure confiance dans les réponses.

Point important au 2026-05-16 : le hackathon lablab/IBM Bob est annoncé du 15 au 17 mai 2026, avec obligation de montrer un usage significatif de Bob et de soumettre un dépôt GitHub public avec rapport IBM Bob exporté. Si l'inscription est déjà faite, le MVP ci-dessous est réaliste.

## 2. Architecture recommandée pour le MVP

### Stack technique

- Langage : Python 3.11 ou 3.12.
- Interface démo : Streamlit, pour aller vite et obtenir une démo web présentable.
- Vector store : Qdrant en Docker, avec embeddings et métadonnées floues stockées ensemble.
- Embeddings : un modèle `sentence-transformers` multilingue léger, par exemple une famille `multilingual-e5`, pour supporter le français et l'anglais sans dépendre d'un gros LLM.
- LLM simple : modèle instruct 7B/8B via Ollama en local ou vLLM sur cloud AMD/ROCm. Le code doit garder un provider interchangeable (`ollama`, `vllm`, `mock`) pour ne pas bloquer la démo si le GPU cloud n'est pas disponible.
- Logique floue : implémentation Python simple et transparente, avec fonctions triangulaires/trapézoïdales et règles pondérées. Éviter au départ une dépendance lourde ou un moteur FIS trop abstrait.

### Structure de projet cible

```text
.
├── .bob/
│   ├── rules/
│   │   └── project_rules.md
│   └── skills/
│       ├── fuzzy-rag-implementation/
│       │   └── SKILL.md
│       ├── rag-evaluation/
│       │   └── SKILL.md
│       └── hackathon-submission/
│           └── SKILL.md
├── data/
│   ├── raw/
│   └── eval/
├── src/
│   └── fuzzy_rag/
│       ├── config.py
│       ├── ingestion.py
│       ├── embeddings.py
│       ├── vector_store.py
│       ├── fuzzy_scoring.py
│       ├── retrieval.py
│       ├── generation.py
│       └── evaluation.py
├── app.py
├── docker-compose.yml
├── requirements.txt
├── README.md
└── PLAN_IMPLEMENTATION_RAG_FLOU.md
```

### Flux fonctionnel

1. Ingestion des documents :
   - Charger des fichiers `.txt`, `.md` et `.pdf` simples.
   - Découper en chunks de 500 à 800 tokens avec 80 à 120 tokens de recouvrement.
   - Conserver les métadonnées : source, titre, date, type, statut officiel/approuvé si disponible.

2. Extraction des attributs flous :
   - `freshness` : score basé sur l'âge du document ou une date fournie.
   - `authority` : score basé sur la source, le statut officiel, le chemin du fichier ou une métadonnée.
   - `complexity` : score basé sur longueur des phrases, densité de termes techniques et structure du texte.
   - `theme_membership` : tags simples par mots-clés au MVP, puis classification LLM ou clustering flou après la démo.

3. Recherche initiale :
   - Encoder la requête.
   - Rechercher `top_k=50` chunks dans Qdrant.
   - Normaliser les scores vectoriels dans `[0, 1]`.

4. Interprétation floue de la requête :
   - Extraire les préférences depuis la requête avec des règles simples :
     - "simple", "vulgarise", "débutant" -> complexité souhaitée faible.
     - "officiel", "approuvé", "fiable" -> autorité souhaitée haute.
     - "récent", "dernière version", "à jour" -> fraîcheur souhaitée haute.
   - Ajouter ensuite un petit parseur LLM seulement si le temps le permet.

5. Reranking par logique floue :
   - Entrées : similarité vectorielle, autorité, fraîcheur, adéquation de complexité, correspondance thématique.
   - Règles MVP :
     - Si similarité haute et autorité haute, pertinence très haute.
     - Si similarité haute et fraîcheur haute, pertinence très haute.
     - Si similarité moyenne et autorité haute et fraîcheur haute, pertinence haute.
     - Si la requête demande une explication simple et que la complexité est faible, bonus de pertinence.
     - Si similarité faible, ne pas dépasser une pertinence moyenne, sauf document très officiel et très récent.
   - Sortie : `fuzzy_relevance` dans `[0, 1]`, plus une explication des règles déclenchées.

6. Génération :
   - Envoyer au LLM les meilleurs passages avec leur score flou, source, autorité, fraîcheur et complexité.
   - Demander une réponse citée, prudente, et signalant les limites si les documents sont faibles.
   - Afficher dans l'UI : réponse, sources, scores vectoriels, scores flous et justification du reranking.

## 3. Intégration IBM Bob

Créer le dossier `.bob` dès le début, car les règles et skills sont un élément visible du projet et aident à démontrer l'usage réel de Bob.

### Règles Bob

Fichier recommandé : `.bob/rules/project_rules.md`

Contenu attendu :

- Toujours préserver l'explicabilité du RAG : chaque changement de ranking doit rester traçable.
- Ne jamais remplacer le score flou par un score opaque sans justification.
- Ajouter ou mettre à jour un test/une métrique quand la logique de retrieval change.
- Documenter les décisions importantes dans le README ou le rapport de soumission.
- Protéger les secrets : utiliser `.env`, ne jamais committer les clés API ou identifiants cloud.

Ajouter aussi un `.bobignore` avec au minimum :

```text
.env
data/raw/private/
qdrant_storage/
*.log
__pycache__/
.venv/
```

### Skills Bob

Créer trois skills spécialisés :

- `fuzzy-rag-implementation` : aide Bob à modifier les modules RAG sans casser l'explicabilité, les scores et les contrats de données.
- `rag-evaluation` : demande à Bob d'ajouter des requêtes de test, de comparer baseline vectorielle vs fuzzy ranking, puis de produire un résumé métrique.
- `hackathon-submission` : aide Bob à préparer README, script de vidéo, slides, checklist de soumission, et rapport des tâches réalisées avec Bob.

Cela suit le modèle IBM Bob actuel : les skills projet vivent sous `.bob/skills/<nom-du-skill>/SKILL.md`, et les règles projet sous `.bob/rules/`.

## 4. Plan de livraison efficace

### Phase 1 - Squelette et démo minimale

- Initialiser le repo Python, `requirements.txt`, `docker-compose.yml` avec Qdrant.
- Créer `.bob/rules`, `.bob/skills` et `.bobignore`.
- Ajouter une UI Streamlit avec upload de documents, ingestion, champ de requête et affichage brut des résultats.
- Ajouter un mode `mock` pour le LLM afin que la démo fonctionne même sans GPU.

Livrable : l'utilisateur peut poser une question et voir les chunks retrouvés par similarité vectorielle.

### Phase 2 - Logique floue explicable

- Implémenter les fonctions d'appartenance : faible, moyen, haut pour similarité, autorité, fraîcheur et complexité.
- Ajouter le moteur de règles pondérées et le score `fuzzy_relevance`.
- Afficher la comparaison `vector_rank` vs `fuzzy_rank`.
- Montrer les règles déclenchées par document.

Livrable : la démo prouve qu'un document officiel/récent peut remonter devant un document seulement proche vectoriellement.

### Phase 3 - Génération augmentée

- Connecter Ollama local ou vLLM/ROCm sur cloud AMD.
- Construire le prompt de génération avec sources et signaux flous.
- Ajouter une réponse citée et une section "confiance/limites".

Livrable : l'assistant répond avec justification et sources.

### Phase 4 - Évaluation et preuve de valeur

- Créer `data/eval/questions.jsonl` avec 10 à 30 requêtes et documents attendus.
- Mesurer baseline vectorielle vs fuzzy ranking :
  - Recall@5 et Recall@10.
  - MRR@10.
  - nDCG@10.
  - taux de documents officiels/récents dans le top 5 quand la requête le demande.
  - latence p50/p95 de retrieval, reranking et génération.
- Ajouter un export CSV/JSON des résultats d'évaluation.

Livrable : un tableau simple montrant où le fuzzy RAG améliore le ranking ou l'explicabilité.

### Phase 5 - Soumission hackathon

- README avec installation, architecture, screenshots et limites connues.
- Démo hébergée ou vidéo locale claire si l'hébergement est instable.
- Rapport IBM Bob exporté, comme demandé par la page de soumission lablab.
- Slides : problème, solution, architecture, démo, métriques, roadmap.

## 5. Cloud AMD et déploiement

Pour aller vite, ne pas dépendre du cloud AMD pour toute l'application. Développer localement avec un LLM mock ou Ollama, puis utiliser AMD seulement pour accélérer l'inférence du LLM et tester la latence.

Option recommandée :

- Développement local : Streamlit + Qdrant + embeddings CPU.
- Test GPU : vLLM compatible ROCm sur AMD Instinct si disponible.
- Déploiement de démo : une VM simple suffit si le LLM est mocké ou hébergé ailleurs ; une instance AMD devient utile pour la génération locale.

AMD propose un AMD Developer Cloud avec accès pay-as-you-go ou crédits selon acceptation. IBM Cloud présente aussi des instances AMD Instinct MI300X, mais l'offre est indiquée comme en disponibilité sélective ; il ne faut donc pas en faire un prérequis bloquant pour la démo.

## 6. Mesure des performances en déploiement réel

### Métriques retrieval

- Recall@k, Precision@k, MRR@k, nDCG@k.
- Différence de rang entre baseline vectorielle et ranking flou.
- Pourcentage de requêtes où un document officiel/récent est correctement remonté.
- Nombre de règles floues déclenchées par réponse.

### Métriques génération

- Taux de réponses avec citations valides.
- Taux de réponses sans source suffisante.
- Score de groundedness via évaluation humaine ou juge LLM avec grille fixe.
- Feedback utilisateur : utile / pas utile, source correcte / source incorrecte.

### Métriques système

- Latence p50/p95/p99 : embedding, vector search, fuzzy reranking, génération.
- Coût par requête et temps GPU consommé.
- Utilisation CPU/GPU/RAM.
- Taux d'erreurs, timeouts, requêtes sans résultat.

### Logs utiles

Chaque requête devrait journaliser :

- texte de requête anonymisé si nécessaire ;
- préférences floues détectées ;
- documents candidats ;
- scores vectoriels et scores flous ;
- règles déclenchées ;
- documents transmis au LLM ;
- feedback utilisateur.

## 7. Roadmap après MVP

- Remplacer les tags thématiques par fuzzy c-means sur embeddings.
- Ajouter le soft-querying multi-vecteurs.
- Apprendre les paramètres des fonctions d'appartenance depuis un dataset annoté.
- Ajouter un reranker cross-encoder pour comparer logique floue, reranking neuronal et approche hybride.
- Exposer une API FastAPI pour intégration produit.
- Ajouter authentification, monitoring Prometheus/Grafana et tests de charge.

## 8. Risques et parades

- Accès GPU AMD indisponible : garder un provider LLM `mock` et un provider local Ollama.
- Trop peu de documents annotés : créer un petit dataset d'évaluation manuel pour démontrer la différence.
- Logique floue perçue comme arbitraire : afficher les règles déclenchées et comparer avec baseline vectorielle.
- Démo trop complexe : prioriser ingestion, retrieval, reranking explicable, puis génération.
- Bob pas assez visible dans la soumission : inclure `.bob`, utiliser les skills pendant le développement, exporter le rapport Bob et le référencer dans le README.

## 9. Sources consultées

- Fichiers locaux : `Projet.txt`, `Instructions_et_règles.txt`.
- IBM Bob - Skills : https://bob.ibm.com/docs/ide/features/skills
- IBM Bob - Rules : https://bob.ibm.com/docs/ide/getting-started/tutorials/standardize-bobs-behavior
- IBM Bob - Best practices et `.bobignore` : https://bob.ibm.com/docs/ide/getting-started/best-practices
- lablab.ai - IBM Bob Hackathon : https://lablab.ai/ai-hackathons/ibm-bob-hackathon
- AMD Developer Cloud : https://www.amd.com/en/developer/resources/cloud-access.html
- IBM Cloud AMD Instinct MI300X : https://www.ibm.com/products/gpu-ai-accelerator/amd
