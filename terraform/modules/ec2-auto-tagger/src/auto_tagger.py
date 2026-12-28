import os

import boto3

ec2 = boto3.client("ec2")


def get_creator(identity):
    if identity.get("type") == "IAMUser":
        return identity["userName"]
    return identity.get("arn", "unknown").split("/")[-1]


def handler(event, context):
    tag_key = os.environ["TAG_KEY"]
    detail = event["detail"]

    if detail.get("errorCode"):
        print("Launch failed, nothing to tag")
        return []

    creator = get_creator(detail["userIdentity"])
    to_tag = []

    for instance in detail["responseElements"]["instancesSet"]["items"]:
        existing = [t["key"] for t in instance.get("tagSet", {}).get("items", [])]
        if tag_key not in existing:
            to_tag.append(instance["instanceId"])

    if to_tag:
        ec2.create_tags(
            Resources=to_tag,
            Tags=[{"Key": tag_key, "Value": creator[:256]}],
        )

    print(f"Tagged {to_tag} with {tag_key}={creator}")
    return to_tag
