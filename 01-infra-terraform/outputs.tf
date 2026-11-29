output "created_namespaces" {
  description = "Les namespaces créés dans le cluster"
  value       = [for ns in kubernetes_namespace.platform_ns : ns.metadata[0].name]
}