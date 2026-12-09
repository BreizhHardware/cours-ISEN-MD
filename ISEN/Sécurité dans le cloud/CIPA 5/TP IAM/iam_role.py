import boto3, json

iam = boto3.client("iam")
acct = boto3.client("sts").get_caller_identity()["Account"]
nom, pre = "marquet", "felix"
user = f"{pre}.{nom}.souscomptepython"
role = f"{pre}-{nom}-role-py"

iam.create_user(UserName=user)
key = iam.create_access_key(UserName=user)["AccessKey"]

asm = {"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"sts:AssumeRole",
       "Resource":f"arn:aws:iam::{acct}:role/{role}"}]}
p1 = iam.create_policy(PolicyName=f"{pre}-{nom}-asmrole-py", PolicyDocument=json.dumps(asm))["Policy"]["Arn"]
iam.attach_user_policy(UserName=user, PolicyArn=p1)

trust = {"Version":"2012-10-17","Statement":[{"Effect":"Allow",
         "Principal":{"AWS":f"arn:aws:iam::{acct}:user/{user}"},"Action":"sts:AssumeRole"}]}
iam.create_role(RoleName=role, AssumeRolePolicyDocument=json.dumps(trust))

lst = {"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"iam:ListAccessKeys",
       "Resource":f"arn:aws:iam::{acct}:user/{pre}.{nom}"}]}
p2 = iam.create_policy(PolicyName=f"{pre}-{nom}-listecles-py", PolicyDocument=json.dumps(lst))["Policy"]["Arn"]
iam.attach_role_policy(RoleName=role, PolicyArn=p2)

# Test : le sous-compte assume le rôle (attendre ~10 s la propagation IAM)
import time; time.sleep(10)
sts = boto3.client("sts", aws_access_key_id=key["AccessKeyId"],
                   aws_secret_access_key=key["SecretAccessKey"])
c = sts.assume_role(RoleArn=f"arn:aws:iam::{acct}:role/{role}", RoleSessionName="tp-py")["Credentials"]
iam2 = boto3.client("iam", aws_access_key_id=c["AccessKeyId"],
                    aws_secret_access_key=c["SecretAccessKey"], aws_session_token=c["SessionToken"])
print(iam2.list_access_keys(UserName=f"{pre}.{nom}")["AccessKeyMetadata"])
