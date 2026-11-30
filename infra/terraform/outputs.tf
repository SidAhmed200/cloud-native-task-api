output "ecr_repository_url" {
  description = "Push the API image here"
  value       = aws_ecr_repository.api.repository_url
}

output "ecs_cluster" {
  value = aws_ecs_cluster.this.name
}

output "database_endpoint" {
  value = aws_db_instance.postgres.address
}
