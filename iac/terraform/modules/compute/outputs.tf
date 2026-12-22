output "asg_name" { value = aws_autoscaling_group.app.name }
output "alb_sg_id" { value = aws_security_group.alb.id }
output "app_sg_id" { value = aws_security_group.app.id }
output "launch_template_id" { value = aws_launch_template.app.id }
output "min_size" { value = var.min_size }
output "max_size" { value = var.max_size }
output "desired_size" { value = var.desired_size }
