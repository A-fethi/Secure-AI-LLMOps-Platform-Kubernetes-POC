variable "kubeconfig_path" {
  description = "Chemin vers le fichier kubeconfig local"
  type        = string
  default     = "~/.kube/config"
}

variable "namespaces" {
  description = "Liste des namespaces pour isoler la plateforme agentique"
  type        = list(string)
  default     = ["ai-serving", "ai-security", "monitoring", "argocd"]
}