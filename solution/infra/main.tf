terraform {
  required_version = ">= 1.5"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.7"
    }
  }
}

provider "docker" {}

variable "image_repo" {
  description = "Image name without the tag"
  type        = string
}

variable "environments" {
  description = "What runs where: one entry per environment"
  type = map(object({
    port       = number
    version    = string
    disk_limit = optional(number, 90)
  }))
}

resource "docker_image" "hostwatch" {
  for_each = var.environments

  name         = "${var.image_repo}:${each.value.version}"
  keep_locally = true
}

resource "docker_container" "hostwatch" {
  for_each = var.environments

  name    = "hostwatch-${each.key}"
  image   = docker_image.hostwatch[each.key].image_id
  restart = "unless-stopped"
  env     = ["DISK_LIMIT=${each.value.disk_limit}"]

  ports {
    internal = 8080
    external = each.value.port
    ip       = "127.0.0.1"
  }
}

output "urls" {
  value = { for name, e in var.environments : name => "http://localhost:${e.port}" }
}
