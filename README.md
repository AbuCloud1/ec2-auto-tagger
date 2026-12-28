# ec2-auto-tagger

Tags new EC2 instances with whoever launched them, so you can find the owner later.

Based on something I run at work in CloudFormation. I rebuilt it from scratch for this, so there's no company code in here. The CloudFormation version is in cloudformation/ and the Terraform version is in terraform/.

How it works: CloudTrail logs the launch, an EventBridge rule picks it up and triggers a Lambda, and the Lambda adds a CreatedBy tag.

To run it:

    cd terraform/example
    terraform init
    terraform plan -out tagger.tfplan
    terraform apply tagger.tfplan

Then launch an instance and check its tags after about 5 minutes. You need a CloudTrail trail switched on in the region or nothing will happen. Don't deploy both versions at once, the names clash.

The tag uses the session name from CloudTrail. In my test account that's a user ID, not an email.

Things I'd add for production: remote state in S3 with locking, a dead letter queue and alarm on the Lambda, and a pipeline to roll it out to multiple accounts.
