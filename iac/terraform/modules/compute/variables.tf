variable "name_prefix" {
  type = string
}

variable "vpc_id" {
  description = "VPC ID the security groups belong to"
  type        = string
}

variable "instance_type" {
  description = "EC2 instance type for app hosts"
  type        = string
  default     = "t3.medium"
}

variable "subnet_ids" {
  description = "Private subnet IDs to launch instances into"
  type        = list(string)
}

variable "min_size" {
  type    = number
  default = 2
}

variable "max_size" {
  type    = number
  default = 6
}

variable "desired_size" {
  type    = number
  default = 2
}

variable "key_name" {
  description = "SSH key pair name (empty = SSM-only access)"
  type        = string
  default     = ""
}

variable "image_id" {
  description = "AMI ID; empty = latest Amazon Linux 2023 via data source"
  type        = string
  default     = ""
}

variable "vpc_cidr" {
  description = "VPC CIDR for internal egress rules"
  type        = string
  default     = "10.0.0.0/16"
}
