# Windows Server 2025 baseline image.
packer {
  required_plugins {
    amazon = {
      source  = "github.com/hashicorp/amazon"
      version = "~> 1.3"
    }
  }
}

variable "region" {
  type    = string
  default = "eu-west-1"
}

variable "instance_type" {
  type    = string
  default = "t3.large"
}

variable "subnet_id" {
  type = string
}

source "amazon-ebs" "windows" {
  region         = var.region
  instance_type  = var.instance_type
  subnet_id      = var.subnet_id
  ami_name       = "pib-windows-base-${formatdate("YYYYMMDD-hhmm", timestamp())}"
  communicator   = "winrm"
  winrm_username = "Administrator"
  winrm_insecure = true   # build-time only; TLS verified post-build

  source_ami_filter {
    filters = {
      name         = "Windows_Server-2025-English-Full-Base-*"
      state        = "available"
    }
    owners      = ["801119661308"] # AWS
    most_recent = true
  }

  launch_block_device_mappings {
    device_name           = "/dev/sda1"
    volume_size           = 60
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  metadata_options {
    http_tokens = "required"
  }

  tags = {
    Name      = "pib-windows-base"
    ManagedBy = "packer"
  }
}

build {
  sources = ["source.amazon-ebs.windows"]

  provisioner "ansible" {
    playbook_file = "../ansible/playbooks/hardening-windows.yml"
    user          = "Administrator"
  }
}
