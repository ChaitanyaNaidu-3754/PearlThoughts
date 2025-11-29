variable "render_api_key" {
  description = "Render API key (set as env var or in Terraform variables)"
  type        = string
  default     = ""
}

variable "repo_url" {
  description = "Git repo URL containing the Strapi application (optional)."
  type        = string
  default     = ""
}

variable "repo_branch" {
  description = "Repository branch to deploy from."
  type        = string
  default     = "main"
}

variable "dockerfile_path" {
  description = "Path to Dockerfile inside repo (or set to 'Dockerfile')."
  type        = string
  default     = "Dockerfile"
}
