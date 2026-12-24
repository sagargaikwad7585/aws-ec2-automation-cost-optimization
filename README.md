# AWS EC2 Automation – Shift-Based Cost Optimization

This repository is based on the project files and implementation notes supplied with the project.

## What the project does
- Manages four EC2 instances using the `AutoSchedule=true` tag.
- Uses a Python AWS Lambda function with Boto3 to check shift windows in India Standard Time (IST).
- Starts/stops the instances according to the configured shifts.
- Keeps Saturday and Sunday outside the configured workdays.
- Uses EventBridge Scheduler to invoke the Lambda function.
- Uses CloudWatch idle-stop alarms (configured in the AWS console).
- Uses separate EventBridge Scheduler stop actions that call EC2 `StopInstances` directly, without Lambda.

## Shift schedule in the supplied project
| Instance Name tag | Shift windows (IST) |
|---|---|
| Bhushan | 18:00–02:00 |
| Sagar | 06:00–09:00 and 22:00–02:00 |
| Sarthak | 13:00–17:00 and 22:00–01:00 |
| Pratiksha | 09:00–17:00 |

The Lambda code uses Monday–Friday as workdays and handles overnight shifts.

## Repository contents
- `lambda/shift_manager.py` – shift-based EC2 start/stop Lambda code from the supplied project document.
- `iam/ec2-tagged-start-stop-policy.json` – IAM policy template based on the supplied policy. Replace `YOUR_AWS_ACCOUNT_ID` with your own AWS account ID before using it.
- `eventbridge/README.md` – schedule setup notes.
- `screenshots/` – add your own screenshots here.

## Setup notes
1. Create the EC2 instances and set each instance's `Name` tag to the matching name in the shift table.
2. Add `AutoSchedule=true` to every instance that should be managed.
3. Create a Lambda function and upload `lambda/shift_manager.py`.
4. Set the Lambda execution role using the policy template in `iam/`. Replace the account ID placeholder; review permissions before deployment.
5. Configure EventBridge Scheduler to invoke the Lambda at the required check times. The supplied project notes list the hours `1, 2, 6, 9, 13, 17, 18, 22` at minute `0`; verify the intended timezone and schedule behavior in AWS.
6. Configure CloudWatch idle-stop alarms as shown in your own console screenshots.
7. Configure the direct EventBridge EC2 stop schedules separately, using the appropriate target role and instance input.

## Important safety notes
- Never commit AWS access keys, secret keys, passwords, `.pem` files, or `.env` files.
- The supplied IAM policy document contained a real account number. This repository uses a placeholder instead; do not publish account-specific identifiers unnecessarily.
- Test the Lambda function and schedules in a non-production environment before enabling them.
- The supplied notes describe CloudWatch idle alarms and direct EventBridge stop schedules; their complete console configuration is not included as code in this repository.

## Results
The project presentation/report describes a reduction from 2,880 planned instance-hours/month to 660 planned instance-hours/month (2,220 hours, approximately 77%). This is a planned running-hour reduction, not a guaranteed 77% reduction in the total AWS bill.
