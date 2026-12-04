# Architecture Technique — Plateforme LLMOps Souveraine

## 1. Vue d'Ensemble et Objectifs
Cette architecture répond aux exigences d'un déploiement **On-Premise souverain** pour une entreprise soumise à la **Loi 09-08 (CNDP)** au Maroc. Aucune donnée sensible ne quitte l'infrastructure interne.

## 2. Flux de Données (Data Flow)
1. **Utilisateur / Application Métier (ex: Agent RFP)** $\rightarrow$ Envoie une requête HTTP POST vers `guardrail-service` (`namespace: ai-security`).
2. **Guardrail Proxy (FastAPI)** $\rightarrow$
   - Vérifie l'absence d'injections de prompt (**OWASP LLM01**). Si détectée : blocage immédiat (`HTTP 403`) et log d'audit.
   - Masque automatiquement les données personnelles marocaines (**CIN, téléphones, emails**) avant l'inférence.
3. **Moteur d'Inférence (`namespace: ai-serving`)** $\rightarrow$ Le proxy transmet le prompt nettoyé via le réseau interne (`ClusterIP`) vers **Ollama** (POC CPU) ou **vLLM** (Production GPU H200).
4. **Observabilité (`namespace: monitoring`)** $\rightarrow$ **Prometheus** collecte les métriques `/metrics` toutes les 15s via un `ServiceMonitor` et les expose dans **Grafana**.

## 3. Isolation & Sécurité (Defense in Depth)
- **Segmentation par Namespaces (Terraform) :** Séparation stricte entre `ai-serving`, `ai-security`, `argocd`, et `monitoring` pour préparer les `NetworkPolicies` et le `RBAC`.
- **Exposition Minimale :** Le moteur LLM (`ollama-service`) n'est accessible qu'en `ClusterIP` interne ; seul le `guardrail-proxy` peut l'interroger.

## 4. Stratégie de Passage en Production (CPU $\rightarrow$ GPU)
| Composant | Environnement POC (Local) | Environnement Production (Datacenter) |
| :--- | :--- | :--- |
| **Cluster Kubernetes** | Kind (v1.32) | Cluster K8s On-Premise + **NVIDIA GPU Operator** |
| **Matériel** | CPU Standard | Serveurs GPU **NVIDIA H200 NVL** (partitionnement **MIG**) |
| **Moteur LLM** | Ollama (`qwen2.5:0.5b`) | **vLLM** (PagedAttention, Continuous Batching) |
| **Observabilité** | `kube-prometheus-stack` + `/metrics` | Prometheus + Grafana + **NVIDIA DCGM Exporter** + **Langfuse** |
