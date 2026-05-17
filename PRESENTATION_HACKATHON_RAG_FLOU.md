# Fuzzy RAG explicable

## Présentation pour IBM Bob Hackathon

**Projet :** RAG à logique floue pour un retrieval plus transparent  
**Objectif :** soumettre une démo crédible, explicable et mesurable  
**Date :** 17 mai 2026

---

# Le problème

Les RAG classiques classent les documents principalement par proximité vectorielle.

Dans un contexte métier, cela ne suffit pas :

- un brouillon peut remonter avant une spécification officielle ;
- un document ancien peut masquer une mise à jour récente ;
- un passage trop technique peut être donné à un utilisateur débutant ;
- le système explique rarement pourquoi une source a été choisie.

**Enjeu hackathon :** rendre le ranking documentaire plus fiable et plus lisible.

---

# Notre angle

**Un RAG explicable qui montre pourquoi un document est choisi, pas seulement qu'il est proche vectoriellement.**

Le système combine :

- similarité sémantique ;
- autorité de la source ;
- fraîcheur du document ;
- adéquation de complexité ;
- règles floues compréhensibles.

La sortie clé est un score `fuzzy_relevance` accompagné des règles déclenchées.

---

# Solution en une vue

```text
Question utilisateur
        |
        v
Recherche vectorielle top-k
        |
        v
Reranking par logique floue
similarité + autorité + fraîcheur + complexité
        |
        v
Réponse LLM citée + explication du ranking
```

Le MVP garde une architecture simple : Streamlit pour la démo, Qdrant pour le vector store, embeddings multilingues, LLM interchangeable (`mock`, Ollama ou vLLM).

---

# Architecture MVP

| Couche | Rôle | Choix proposé |
|---|---|---|
| Interface | Upload, requête, comparaison des rankings | Streamlit |
| Ingestion | PDF, TXT, MD, découpage en chunks | Python |
| Indexation | Embeddings + métadonnées | sentence-transformers + Qdrant |
| Retrieval | Baseline vectorielle | top-k candidates |
| Reranking | Score explicable | moteur de règles floues |
| Génération | Réponse citée | provider LLM interchangeable |

Le mode `mock` évite de bloquer la démo si le GPU ou le provider LLM n'est pas disponible.

---

# Attributs flous

| Attribut | Question traitée | Exemple de signal |
|---|---|---|
| Similarité | Le contenu répond-il au sujet ? | score vectoriel normalisé |
| Autorité | La source est-elle fiable ? | officiel, approuvé, brouillon |
| Fraîcheur | Le document est-il à jour ? | âge du document |
| Complexité | Le niveau correspond-il à la demande ? | phrases longues, densité technique |
| Thème | Le document appartient-il au bon domaine ? | mots-clés au MVP |

Ces attributs restent interprétables par un jury et modifiables par domaine.

---

# Règles explicables

Exemples de règles MVP :

- si la similarité est haute et l'autorité haute, la pertinence devient très haute ;
- si la similarité est haute et la fraîcheur haute, la pertinence devient très haute ;
- si la similarité est moyenne mais autorité et fraîcheur sont hautes, la pertinence reste haute ;
- si la requête demande une explication simple, les documents moins complexes reçoivent un bonus ;
- si la similarité est faible, la pertinence est plafonnée sauf source exceptionnelle.

Chaque résultat peut afficher les règles qui ont contribué au score final.

---

# Expérience de démo

1. L'utilisateur charge des documents.
2. Le système crée les chunks, embeddings et métadonnées floues.
3. L'utilisateur pose une question avec une intention claire :
   `Je veux la documentation officielle récente, expliquée simplement.`
4. L'interface affiche deux colonnes :
   baseline vectorielle et ranking flou.
5. Le LLM génère une réponse citée avec les sources retenues.

Le jury voit immédiatement la différence entre "proche" et "pertinent pour le contexte".

---

# Intégration IBM Bob

Le projet rend l'usage de Bob visible dans le dépôt :

- `.bob/rules/project_rules.md` pour protéger l'explicabilité du RAG ;
- `.bob/skills/fuzzy-rag-implementation/` pour guider les changements du moteur ;
- `.bob/skills/rag-evaluation/` pour structurer les métriques ;
- `.bob/skills/hackathon-submission/` pour préparer README, démo et checklist ;
- `.bobignore` pour exclure secrets, caches et données privées.

Cette structure montre que Bob n'est pas seulement mentionné : il est intégré au workflow projet.

---

# Preuve de valeur

| Axe | Mesure proposée |
|---|---|
| Qualité retrieval | Recall@5, Recall@10, MRR@10, nDCG@10 |
| Effet fuzzy | différence de rang entre baseline et ranking flou |
| Autorité | taux de documents officiels dans le top 5 |
| Fraîcheur | taux de documents récents quand la requête le demande |
| Explicabilité | nombre de règles déclenchées et affichées |
| Système | latence p50/p95/p99 par étape |

L'objectif n'est pas seulement d'avoir une réponse, mais de prouver pourquoi elle est défendable.

---

# Stratégie de livraison

**Phase 1 : démo minimale**  
Ingestion, recherche vectorielle, UI Streamlit, mode LLM `mock`.

**Phase 2 : logique floue**  
Fonctions d'appartenance, règles pondérées, comparaison vector vs fuzzy.

**Phase 3 : génération augmentée**  
Prompt avec sources, signaux flous, citations et limites.

**Phase 4 : évaluation**  
Jeu de questions, métriques retrieval, export CSV ou JSON.

**Phase 5 : soumission**  
README, vidéo démo, rapport IBM Bob exporté, PDF de présentation.

---

# Déploiement et robustesse

Le MVP ne dépend pas d'un seul environnement.

- Local : Streamlit + Qdrant + embeddings CPU + LLM `mock`.
- Local avancé : Ollama pour générer des réponses sans cloud.
- Cloud GPU : vLLM compatible ROCm sur AMD si disponible.
- Démo : le mode `mock` garde l'application présentable même sans GPU.

Ce choix réduit le risque de panne le jour de la soumission.

---

# Risques et parades

| Risque | Parade |
|---|---|
| GPU AMD indisponible | provider `mock` et option Ollama |
| Peu de données annotées | petit dataset manuel de 10 à 30 questions |
| Règles floues perçues comme arbitraires | afficher scores et règles déclenchées |
| Démo trop complexe | prioriser ingestion, retrieval, reranking, explication |
| Bob pas assez visible | inclure `.bob`, skills, règles et rapport exporté |

Le projet est conçu pour rester présentable même si une brique avancée manque.

---

# Roadmap après MVP

- Fuzzy c-means sur embeddings pour les thèmes.
- Soft-querying multi-vecteurs.
- Apprentissage des poids et fonctions d'appartenance.
- Comparaison avec un reranker cross-encoder.
- API FastAPI pour intégration produit.
- Monitoring Prometheus/Grafana et tests de charge.

La base MVP reste simple, mais ouvre une trajectoire scientifique claire.

---

# Conclusion

Fuzzy RAG transforme le retrieval en décision explicable.

Pour le hackathon, la proposition est forte parce qu'elle combine :

- une démo réaliste ;
- une innovation facile à comprendre ;
- une intégration visible d'IBM Bob ;
- une évaluation mesurable ;
- une architecture qui survit aux contraintes de temps et de GPU.

**Message clé :** un RAG utile en entreprise doit être pertinent, sourçable et explicable.
