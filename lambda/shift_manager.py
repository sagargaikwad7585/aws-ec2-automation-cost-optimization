import boto3
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

ec2 = boto3.client("ec2", region_name="ap-south-1")

# (start_hour, end_hour) IST. end < start  shift >
# key = instance Name tag
SHIFTS = {
    "Bhushan":   [(18, 2)],
    "Sagar":     [(6, 9), (22, 2)],
    "Sarthak":   [(13, 17), (22, 1)],
    "Pratiksha": [(9, 17)],
}

WORKDAYS = {0, 1, 2, 3, 4}  # Mounday to Friday (shift Day)

def get_instances():
    """AutoSchedule=true  instances {Name: InstanceId} ."""
    found = {}
    paginator = ec2.get_paginator("describe_instances")
    pages = paginator.paginate(
        Filters=[
            {"Name": "tag:AutoSchedule", "Values": ["true"]},
            {"Name": "instance-state-name",
             "Values": ["pending", "running", "stopping", "stopped"]},
        ]
    )
    for page in pages:
        for reservation in page["Reservations"]:
            for inst in reservation["Instances"]:
                name = next(
                    (t["Value"] for t in inst.get("Tags", []) if t["Key"] == "Name"),
                    None,
                )
                if name:
                    found[name] = inst["InstanceId"]
    return found

def should_run(now, windows):
    today_work = now.weekday() in WORKDAYS
    yesterday_work = (now - timedelta(days=1)).weekday() in WORKDAYS

    for start, end in windows:
        if start < end:
            if today_work and start <= now.hour < end:
                return True
        else:
            if today_work and now.hour >= start:
                return True
            if yesterday_work and now.hour < end:
                return True
    return False

def lambda_handler(event, context):
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    instances = get_instances()
    print("FOUND:", instances)

    start_names, stop_names = [], []
    for name, windows in SHIFTS.items():
        if name not in instances:
            print(f"WARNING: '{name}'  tagged instance not found")
            continue
        (start_names if should_run(now, windows) else stop_names).append(name)

    if start_names:
        ec2.start_instances(InstanceIds=[instances[n] for n in start_names])
    if stop_names:
        ec2.stop_instances(InstanceIds=[instances[n] for n in stop_names])

    result = {
        "time_ist": now.isoformat(),
        "started": start_names,
        "stopped": stop_names,
    }
    print(result)
    return result




