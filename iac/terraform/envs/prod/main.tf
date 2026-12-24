module "network" {
  source = "../../modules/network"

  name_prefix          = "pib-prod"
  vpc_cidr             = "10.45.0.0/16"
  public_subnet_cidrs  = ["10.45.0.0/24", "10.45.1.0/24"]
  private_subnet_cidrs = ["10.45.10.0/24", "10.45.11.0/24"]
  enable_flow_logs     = true
}

module "compute" {
  source = "../../modules/compute"

  name_prefix  = "pib-prod"
  vpc_id       = module.network.vpc_id
  subnet_ids   = module.network.private_subnet_ids
  vpc_cidr     = module.network.vpc_cidr
  min_size     = 3
  max_size     = 8
  desired_size = 3
}
