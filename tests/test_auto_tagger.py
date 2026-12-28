import os
import sys
from pathlib import Path

import boto3
import pytest
import yaml
from moto import mock_aws

ROOT = Path(__file__).parent.parent
SRC = ROOT / "terraform/modules/ec2-auto-tagger/src"
sys.path.insert(0, str(SRC))

os.environ.update(
    AWS_DEFAULT_REGION="eu-west-2",
    AWS_ACCESS_KEY_ID="testing",
    AWS_SECRET_ACCESS_KEY="testing",
    TAG_KEY="CreatedBy",
)

SSO_USER = {
    "type": "AssumedRole",
    "arn": "arn:aws:sts::123456789012:assumed-role/Engineer/sam@example.com",
}


@pytest.fixture
def aws():
    with mock_aws():
        import auto_tagger

        ec2 = boto3.client("ec2")
        auto_tagger.ec2 = ec2
        image = ec2.describe_images()["Images"][0]["ImageId"]
        launched = ec2.run_instances(ImageId=image, MinCount=2, MaxCount=2)
        ids = [i["InstanceId"] for i in launched["Instances"]]
        yield auto_tagger, ec2, ids


def make_event(ids, identity=SSO_USER, tags=None):
    items = [{"instanceId": i, "tagSet": {"items": tags or []}} for i in ids]
    return {
        "detail": {
            "userIdentity": identity,
            "responseElements": {"instancesSet": {"items": items}},
        }
    }


def tags_of(ec2, instance_id):
    found = ec2.describe_tags(
        Filters=[{"Name": "resource-id", "Values": [instance_id]}]
    )["Tags"]
    return {t["Key"]: t["Value"] for t in found}


def test_tags_every_instance_in_the_launch(aws):
    tagger, ec2, ids = aws
    tagger.handler(make_event(ids), None)
    assert [tags_of(ec2, i)["CreatedBy"] for i in ids] == ["sam@example.com"] * 2


def test_uses_the_name_of_an_iam_user(aws):
    tagger, ec2, ids = aws
    user = {"type": "IAMUser", "userName": "alex", "arn": "arn:aws:iam::1:user/alex"}
    tagger.handler(make_event(ids, identity=user), None)
    assert tags_of(ec2, ids[0])["CreatedBy"] == "alex"


def test_leaves_an_existing_tag_alone(aws):
    tagger, ec2, ids = aws
    tags = [{"key": "CreatedBy", "value": "set-at-launch"}]
    assert tagger.handler(make_event(ids, tags=tags), None) == []
    assert tags_of(ec2, ids[0]) == {}


def test_ignores_a_failed_launch(aws):
    tagger, _, _ = aws
    event = {"detail": {"errorCode": "Client.UnauthorizedOperation"}}
    assert tagger.handler(event, None) == []


def test_cloudformation_uses_the_same_code():
    class Loader(yaml.SafeLoader):
        pass

    Loader.add_multi_constructor("!", lambda loader, suffix, node: None)
    template = yaml.load(
        (ROOT / "cloudformation/template.yaml").read_text(), Loader
    )
    inline = template["Resources"]["Function"]["Properties"]["Code"]["ZipFile"]
    assert inline.strip() == (SRC / "auto_tagger.py").read_text().strip()
