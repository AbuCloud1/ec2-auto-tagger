variable "name" {
  description = "Name used for every resource."
  type        = string
  default     = "ec2-auto-tagger"
}

variable "tag_key" {
  description = "Tag key added to new instances."
  type        = string
  default     = "CreatedBy"

  validation {
    condition     = !startswith(lower(var.tag_key), "aws:")
    error_message = "Tag keys starting with aws: are reserved by AWS."
  }
}

variable "log_retention_days" {
  description = "How long to keep the Lambda logs."
  type        = number
  default     = 30

  validation {
    condition     = contains([7, 14, 30, 90, 365], var.log_retention_days)
    error_message = "log_retention_days must be 7, 14, 30, 90 or 365."
  }
}
