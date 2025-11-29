terraform {
  required_providers {
    fly = {
      source  = "superfly/fly"
      version = "0.7.26"
    }
  }
}

provider "fly" {
  # Requires user to set FLY_API_TOKEN as env var locally
}

resource "fly_app" "strapi" {
  name = "strapi-app"
  organization = "personal"
  services {
    internal_port = 1337
    protocol = "tcp"
  }
}

resource "fly_postgresql" "db" {
  name = "strapi-db"
  app = fly_app.strapi.name
  plan = "shared-basic"
}

output "app_name" {
  value = fly_app.strapi.name
}

output "db_connection_string" {
  value = fly_postgresql.db.uri
}
