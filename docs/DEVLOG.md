## Phase 01 - Infrastructure IaC (Terraform + Kind)
- **Date :** 28/11/2026
- **Action :** Création du cluster local Kubernetes et isolation logique via 4 namespaces (`ai-serving`, `ai-security`, `monitoring`, `argocd`) en utilisant `for_each` dans Terraform.
- **Concept clé :** Segmentation logique pour préparer les politiques RBAC et NetworkPolicies (Fiche 1).
## Phase 02 - LLM Serving Engine (Ollama Local + vLLM Prod Reference)
- **Date :** 28/11/2026
- **Action :** Déploiement d'Ollama dans `ai-serving` avec un `PersistentVolumeClaim` (5Gi) pour conserver les poids du modèle `qwen2.5:0.5b` et exposition interne via un `ClusterIP`.
- **Architecture Prod :** Ajout du manifeste de référence `vllm-h200.yaml` ciblant les GPU NVIDIA (H200 / MIG) via l'opérateur GPU Kubernetes (Fiche 1).

## Phase 03 - AI Guardrail Proxy & Compliance (Loi 09-08 / OWASP LLM01)
- **Date :** 28/11/2026
- **Action :** Développement d'un proxy FastAPI déployé dans `ai-security` filtrant les données personnelles (téléphones marocains, CIN, emails) et bloquant les tentatives de Prompt Injection avant d'atteindre le moteur LLM.
- **Validation :** Tests réussis (masquage PII `[PHONE_REDACTED]`/`[CIN_REDACTED]` et blocage HTTP 403 sur injection).

## Phase 04 - GitOps Continuous Deployment (ArgoCD)
- **Date :** 28/11/2026
- **Action :** Installation d'ArgoCD dans le namespace `argocd` et configuration d'une `Application` pointant vers le dépôt GitHub (`03-guardrail-proxy/k8s`) avec `automated.selfHeal: true`.
- **Troubleshooting :** Résolution de l'erreur `metadata.annotations: Too long` sur le CRD `applicationsets.argoproj.io` via l'utilisation de `kubectl apply --server-side`.

## Phase 05 - Infrastructure & AI Observability (Prometheus + Grafana)
- **Date :** 28/11/2026
- **Action :** Déploiement de `kube-prometheus-stack` via Helm dans le namespace `monitoring`, instrumentation du `guardrail-proxy` (`v1.1`) avec `/metrics` (`prometheus-fastapi-instrumentator`), et configuration d'un `ServiceMonitor` pour collecter le trafic (`2xx` vs `4xx` bloqués). Ajout du manifeste de référence `dcgm-gpu-servicemonitor.yaml` pour la supervision GPU NVIDIA en production.
- **Troubleshooting :** Résolution de la non-détection du `ServiceMonitor` par Prometheus Operator en alignant le sélecteur de labels (`release: monitoring` sur le `ServiceMonitor` et `app: guardrail-proxy` sur le `Service` exposé sur le port nommé `http`).
