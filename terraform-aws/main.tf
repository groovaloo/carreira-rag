# Infraestrutura AWS do carreira-rag, descrita em Terraform.
# Corre contra o LocalStack (AWS simulada, localhost:4566). Para a AWS real:
# apagar o bloco "endpoints", as chaves de teste e os "skip_*", e usar credenciais reais.
terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.80" }
  }
}

variable "ambiente" {
  type    = string
  default = "dev"
}

provider "aws" {
  region                      = "eu-west-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true
  endpoints {
    s3         = "http://localhost:4566"
    ec2        = "http://localhost:4566"
    iam        = "http://localhost:4566"
    logs       = "http://localhost:4566"
    cloudwatch = "http://localhost:4566"
    sqs        = "http://localhost:4566"
    sts        = "http://localhost:4566"
  }
}

# --- Rede: VPC, sub-rede privada e grupo de segurança (só entra tráfego 8000 de dentro da VPC)
resource "aws_vpc" "rag" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_hostnames = true
  tags                 = { Name = "carreira-rag-${var.ambiente}" }
}

resource "aws_subnet" "privada" {
  vpc_id            = aws_vpc.rag.id
  cidr_block        = "10.20.1.0/24"
  availability_zone = "eu-west-1a"
  tags              = { Name = "carreira-rag-privada" }
}

resource "aws_security_group" "servico" {
  name        = "carreira-rag-servico"
  description = "Acesso ao servico RAG apenas de dentro da VPC"
  vpc_id      = aws_vpc.rag.id
  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = [aws_vpc.rag.cidr_block]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# --- Armazenamento: backups da base vetorial, com versões e sem acesso público
resource "aws_s3_bucket" "backups" {
  bucket = "carreira-rag-backups-${var.ambiente}"
}

resource "aws_s3_bucket_versioning" "backups" {
  bucket = aws_s3_bucket.backups.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_public_access_block" "backups" {
  bucket                  = aws_s3_bucket.backups.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# --- Permissões mínimas: o serviço só lê e escreve neste bucket
data "aws_iam_policy_document" "assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "servico" {
  name               = "carreira-rag-servico"
  assume_role_policy = data.aws_iam_policy_document.assume.json
}

data "aws_iam_policy_document" "acesso_s3" {
  statement {
    actions   = ["s3:GetObject", "s3:PutObject"]
    resources = ["${aws_s3_bucket.backups.arn}/*"]
  }
  statement {
    actions   = ["s3:ListBucket"]
    resources = [aws_s3_bucket.backups.arn]
  }
}

resource "aws_iam_role_policy" "s3" {
  name   = "acesso-backups"
  role   = aws_iam_role.servico.id
  policy = data.aws_iam_policy_document.acesso_s3.json
}

# --- Observabilidade: registos e alarme de erros
resource "aws_cloudwatch_log_group" "servico" {
  name              = "/carreira-rag/${var.ambiente}"
  retention_in_days = 14
}

resource "aws_cloudwatch_metric_alarm" "erros" {
  alarm_name          = "carreira-rag-erros"
  namespace           = "carreira-rag"
  metric_name         = "pedidos_com_erro"
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 5
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
}

output "bucket" { value = aws_s3_bucket.backups.bucket }
output "role" { value = aws_iam_role.servico.arn }
output "vpc" { value = aws_vpc.rag.id }
