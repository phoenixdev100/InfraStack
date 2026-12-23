# Mock-provider tests: validate wiring without touching AWS.
# Run: terraform -chdir=envs/dev test

mock_provider "aws" {
  mock_data "aws_ami" {
    defaults = {
      id = "ami-0123456789abcdef0"
    }
  }
}

run "dev_environment_is_small" {
  command = plan

  assert {
    condition     = module.compute.min_size == 1
    error_message = "dev ASG min_size must be 1"
  }

  assert {
    condition     = module.compute.max_size == 2
    error_message = "dev ASG max_size must be 2"
  }
}

run "network_has_two_azs" {
  command = plan

  assert {
    condition     = length(module.network.private_subnet_ids) == 2
    error_message = "expected private subnets in 2 AZs"
  }
}
