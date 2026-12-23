module "network" {
  source = "../../modules/network"

  name_prefix          = "pib-dev"
  vpc_cidr             = "10.194.0.0/16"
  public_subnet_cidrs  = ["10.194.0.0/24", "10.194.1.0/24"]
  private_subnet_cidrs = ["10.194.10.0/24", "10.194.11.0/24"]
  enable_flow_logs     = false
}

module "compute" {
  source = "../../modules/compute"

  name_prefix  = "pib-dev"
  vpc_id       = module.network.vpc_id
  subnet_ids   = module.network.private_subnet_ids
  vpc_cidr     = module.network.vpc_cidr
  min_size     = 1
  max_size     = 2
  desired_size = 1
}
