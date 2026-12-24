mock_provider "aws" {
  mock_data "aws_ami" {
    defaults = {
      id = "ami-0123456789abcdef0"
    }
  }
}

run "prod_is_redundant" {
  command = plan

  assert {
    condition     = module.compute.min_size >= 3
    error_message = "prod ASG min_size must be >= 3"
  }

  assert {
    condition     = module.network.enable_flow_logs
    error_message = "prod must have VPC flow logs enabled"
  }
}
