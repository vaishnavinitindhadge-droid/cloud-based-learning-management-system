resource "aws_s3_bucket" "lms_bucket" {
  bucket = "cloud-lms-learning-bucket-2026"

  tags = {
    Name        = "Cloud LMS Learning Bucket"
    Project     = "Cloud-based Learning Management System"
    Environment = "Development"
  }
}

resource "aws_security_group" "lms_sg" {
  name        = "cloud-lms-security-group"
  description = "Allow HTTP access to Cloud LMS"
  vpc_id      = "vpc-0702c3a300791b1b9"

  ingress {
    description = "Allow HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name    = "Cloud LMS Security Group"
    Project = "Cloud LMS"
  }
}

resource "aws_instance" "lms_server" {
  ami                    = "ami-0cdfc1e40cc5ca08a"
  instance_type          = "t3.micro"
  subnet_id              = "subnet-00d8ff15d63ff292c"
  vpc_security_group_ids = [aws_security_group.lms_sg.id]

  user_data = <<-EOF
    #!/bin/bash
    dnf update -y
    dnf install -y httpd
    systemctl enable httpd
    systemctl start httpd
    echo "<h1>Cloud-Based Learning Management System</h1><p>Welcome to Cloud LMS</p>" > /var/www/html/index.html
  EOF

  tags = {
    Name    = "Cloud-LMS-Server"
    Project = "Cloud LMS"
  }
}