# Cria o cluster Kubernetes local (kind) e faz o deploy do carreira-rag como código.
terraform {
  required_providers {
    kind       = { source = "tehcyx/kind", version = "~> 0.6" }
    kubernetes = { source = "hashicorp/kubernetes", version = "~> 2.33" }
  }
}

resource "kind_cluster" "rag" {
  name           = "carreira-rag"
  wait_for_ready = true
}

provider "kubernetes" {
  host                   = kind_cluster.rag.endpoint
  client_certificate     = kind_cluster.rag.client_certificate
  client_key             = kind_cluster.rag.client_key
  cluster_ca_certificate = kind_cluster.rag.cluster_ca_certificate
}

resource "kubernetes_deployment" "rag" {
  metadata { name = "carreira-rag" }
  spec {
    replicas = 1
    selector { match_labels = { app = "carreira-rag" } }
    template {
      metadata { labels = { app = "carreira-rag" } }
      spec {
        container {
          name              = "rag"
          image             = "carreira-rag:local"
          image_pull_policy = "IfNotPresent"
          port { container_port = 8000 }
          readiness_probe {
            http_get {
              path = "/health"
              port = 8000
            }
            initial_delay_seconds = 20
          }
        }
      }
    }
  }
}

resource "kubernetes_service" "rag" {
  metadata { name = "carreira-rag" }
  spec {
    selector = { app = "carreira-rag" }
    port {
      port        = 80
      target_port = 8000
    }
  }
}
