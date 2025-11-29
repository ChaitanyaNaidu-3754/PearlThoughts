/*
  Terraform example for Render.com to deploy Strapi with a managed Postgres.

  Notes:
  - You must set the environment variable RENDER_API_KEY before running Terraform
    (Render provider requires an API key).
  - This file is a starting template. Verify resource names/plans against the
    Render Terraform provider docs: https://registry.terraform.io/providers/render/api/latest/docs
*/

terraform {
  required_providers {
    render = {
      source  = "render/api"
      version = "~> 0.6"
    }
  }
}

provider "render" {
  api_key = var.render_api_key
}

resource "render_postgres" "strapi_db" {
  name   = "strapi-postgres-db"
  plan   = "starter"    # free tier plan name may differ by region/provider
  region = "oregon"
}

resource "render_service" "strapi" {
  name          = "strapi-app"
  service_type  = "web"
  repo          = var.repo_url
  branch        = var.repo_branch
  env           = "docker"
  dockerfile_path = var.dockerfile_path

  plan = "free" # choose an available free plan

  env_vars = {
    DATABASE_URL = render_postgres.strapi_db.database_url
    NODE_ENV     = "production"
  }
}

output "strapi_url" {
  value = render_service.strapi.service_url
}

output "db_connection_string" {
  value = render_postgres.strapi_db.database_url
}
