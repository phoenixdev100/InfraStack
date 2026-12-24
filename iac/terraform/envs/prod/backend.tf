# Remote state - configure per environment. Local state is dev-only.
# terraform {
#   backend "s3" {
#     bucket         = "pib-tfstate-ENV"
#     key            = "ENV/terraform.tfstate"
#     region         = "eu-west-1"
#     dynamodb_table = "pib-tf-locks"
#     encrypt        = true
#   }
# }
