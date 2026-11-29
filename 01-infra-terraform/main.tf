terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.25"
    }
  }
}

provider "kubernetes" {
  config_path = var.kubeconfig_path
}

resource "kubernetes_namespace" "platform_ns" {
  for_each = toset(var.namespaces)

  metadata {
    name = each.value
    labels = {
      managed-by = "terraform"
      project    = "sovereign-llmops"
    }
  }
}