output "lms_bucket_name" {
  value = aws_s3_bucket.lms_bucket.bucket
}

output "lms_bucket_arn" {
  value = aws_s3_bucket.lms_bucket.arn
}