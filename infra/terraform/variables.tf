variable "project" {
  description = "Name prefix for every resource"
  type        = string
  default     = "task-api"
}

variable "region" {
  description = "AWS region"
  type        = string
  default     = "eu-west-3" # Paris
}

variable "image_tag" {
  description = "Container image tag pushed to ECR by the CD pipeline"
  type        = string
  default     = "latest"
}

variable "desired_count" {
  description = "Number of running API tasks"
  type        = number
  default     = 2
}

variable "db_instance_class" {
  description = "RDS instance size"
  type        = string
  default     = "db.t4g.micro"
}
