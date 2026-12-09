import json
import time

import boto3

iam = boto3.client("iam")
acct = boto3.client("sts").get_caller_identity()["Account"]

nom, pre = "marquet", "felix"
user = f"{pre}.{nom}.souscomptepython"
role = f"{pre}-{nom}-role-py"
target_user = f"{pre}.{nom}"  # compte dont on liste les clés

# 1. Sous-compte + clé d'accès
iam.create_user(UserName=user)
key = iam.create_access_key(UserName=user)["AccessKey"]

# 2. Politique "peut assumer le rôle" attachée au sous-compte
asm = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": "sts:AssumeRole",
        "Resource": f"arn:aws:iam::{acct}:role/{role}",
    }],
}
p1 = iam.create_policy(
    PolicyName=f"{pre}-{nom}-asmrole-py", PolicyDocument=json.dumps(asm)
)["Policy"]["Arn"]
iam.attach_user_policy(UserName=user, PolicyArn=p1)

# 3. Rôle avec relation de confiance envers le sous-compte
trust = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": {"AWS": f"arn:aws:iam::{acct}:user/{user}"},
        "Action": "sts:AssumeRole",
    }],
}
for _ in range(10):
    try:
        iam.create_role(RoleName=role, AssumeRolePolicyDocument=json.dumps(trust))
        break
    except iam.exceptions.MalformedPolicyDocumentException:
        time.sleep(3)  # attend la propagation IAM
else:
    raise SystemExit("Le rôle n'a pas pu être créé")

# 4. Politique "lister les clés" attachée au rôle
lst = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": "iam:ListAccessKeys",
        "Resource": f"arn:aws:iam::{acct}:user/{target_user}",
    }],
}
p2 = iam.create_policy(
    PolicyName=f"{pre}-{nom}-listecles-py", PolicyDocument=json.dumps(lst)
)["Policy"]["Arn"]
iam.attach_role_policy(RoleName=role, PolicyArn=p2)

# 5. Test : le sous-compte assume le rôle puis liste les clés
time.sleep(10)  # propagation IAM de la clé du sous-compte
sts = boto3.client(
    "sts",
    aws_access_key_id=key["AccessKeyId"],
    aws_secret_access_key=key["SecretAccessKey"],
)
for _ in range(10):
    try:
        c = sts.assume_role(
            RoleArn=f"arn:aws:iam::{acct}:role/{role}", RoleSessionName="tp-py"
        )["Credentials"]
        break
    except sts.exceptions.ClientError:
        time.sleep(3)
else:
    raise SystemExit("assume_role a échoué")

iam2 = boto3.client(
    "iam",
    aws_access_key_id=c["AccessKeyId"],
    aws_secret_access_key=c["SecretAccessKey"],
    aws_session_token=c["SessionToken"],
)
print(iam2.list_access_keys(UserName=target_user)["AccessKeyMetadata"])
