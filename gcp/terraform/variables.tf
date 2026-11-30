variable "project_id" {
  description = "Your own Google Cloud project with billing enabled."
  type        = string
}

variable "region" {
  description = "Region for Artifact Registry and Cloud Run."
  type        = string
  default     = "us-central1"
}

variable "lab_name" {
  description = "Unique name for the resources owned by this Terraform state."
  type        = string

  validation {
    condition     = can(regex("^day16-[a-z0-9]([a-z0-9-]{0,22}[a-z0-9])?$", var.lab_name))
    error_message = "Use a day16- name with lowercase letters, digits and hyphens, up to 30 characters."
  }
}

variable "enable_project_services" {
  description = "Manage activation of the lab's project APIs. Terraform leaves the APIs enabled at destroy."
  type        = bool
  default     = false
}

variable "llm_provider" {
  description = "Provider used by the chatbot."
  type        = string
  default     = "openai"

  validation {
    condition     = contains(["openai", "gemini", "claude", "deepseek", "openrouter"], var.llm_provider)
    error_message = "Choose openai, gemini, claude, deepseek, or openrouter."
  }
}

variable "llm_model" {
  description = "Model ID for the selected provider."
  type        = string
  default     = "gpt-4.1-mini"
}

variable "invoker_member" {
  description = "Optional user, group or service account to grant Cloud Run Invoker on this service."
  type        = string
  default     = null

  validation {
    condition     = var.invoker_member == null ? true : can(regex("^(user|group|serviceAccount):[^[:space:]]+$", var.invoker_member))
    error_message = "Use a specific user:, group: or serviceAccount: member."
  }
}

variable "deployment" {
  description = "Leave null to provision only foundations. Set the Artifact Registry image digest after adding an LLM key version."
  type = object({
    image_digest   = string
    release        = optional(string, "v1")
    secret_version = optional(string, "1")
  })
  default = null

  validation {
    condition = var.deployment == null ? true : (
      can(regex("^sha256:[0-9a-f]{64}$", var.deployment.image_digest)) &&
      can(regex("^[1-9][0-9]*$", var.deployment.secret_version))
    )
    error_message = "Provide a sha256 image digest and a numbered secret version."
  }
}

variable "llm_secret_id" {
  description = "Existing lab secret name to preserve when migrating a state."
  type        = string
  default     = null
}
