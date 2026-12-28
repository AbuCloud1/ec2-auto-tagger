terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "eu-west-2"

  default_tags {
    tags = {
      Project   = "ec2-auto-tagger"
      ManagedBy = "terraform"
    }
  }
}

module "ec2_auto_tagger" {
  source = "../modules/ec2-auto-tagger"

  tag_key            = "CreatedBy"
  log_retention_days = 14
}

output "function_name" {
  value = module.ec2_auto_tagger.function_name
}

output "log_group_name" {
  value = module.ec2_auto_tagger.log_group_name
}
