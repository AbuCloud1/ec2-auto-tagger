output "function_name" {
  description = "Name of the Lambda function."
  value       = aws_lambda_function.this.function_name
}

output "log_group_name" {
  description = "Where to look when checking a run."
  value       = aws_cloudwatch_log_group.this.name
}
