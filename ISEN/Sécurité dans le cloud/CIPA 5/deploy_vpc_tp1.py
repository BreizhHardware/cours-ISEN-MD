#!/usr/bin/env python3
"""Automatisation du déploiement réseau du VPC AWS (TP 1)."""

import argparse
import boto3
from botocore.exceptions import ClientError

DEFAULT_REGION = "us-east-1"
DEFAULT_AZ = "us-east-1a"
DEFAULT_SSH_CIDR = "185.185.119.35/32"
DEFAULT_SUFFIX = "VPC-TP1"

VPC_CIDR = "10.0.0.0/24"
PUBLIC_SUBNET_CIDR = "10.0.0.0/28"
PRIVATE_SUBNET_CIDR = "10.0.0.16/28"


def _tags(resource_type: str, name: str) -> list[dict]:
    """Construit une TagSpecification AWS standard avec le tag Name."""
    return [
        {
            "ResourceType": resource_type,
            "Tags": [{"Key": "Name", "Value": name}],
        }
    ]


def create_vpc(ec2, suffix: str) -> str:
    """Crée le VPC et active le support DNS."""
    resp = ec2.create_vpc(
        CidrBlock=VPC_CIDR,
        TagSpecifications=_tags("vpc", suffix),
    )
    vpc_id = resp["Vpc"]["VpcId"]
    ec2.get_waiter("vpc_available").wait(VpcIds=[vpc_id])

    ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsSupport={"Value": True})
    ec2.modify_vpc_attribute(VpcId=vpc_id, EnableDnsHostnames={"Value": True})
    print(f"[+] VPC créé ({suffix}) : {vpc_id} ({VPC_CIDR})")
    return vpc_id


def create_subnets(ec2, vpc_id: str, az: str, suffix: str) -> tuple[str, str]:
    """Crée les sous-réseaux public et privé dans le VPC."""
    pub = ec2.create_subnet(
        VpcId=vpc_id,
        CidrBlock=PUBLIC_SUBNET_CIDR,
        AvailabilityZone=az,
        TagSpecifications=_tags("subnet", f"PUBLIC-SUB-{suffix}"),
    )
    pub_id = pub["Subnet"]["SubnetId"]
    ec2.modify_subnet_attribute(SubnetId=pub_id, MapPublicIpOnLaunch={"Value": True})

    priv = ec2.create_subnet(
        VpcId=vpc_id,
        CidrBlock=PRIVATE_SUBNET_CIDR,
        AvailabilityZone=az,
        TagSpecifications=_tags("subnet", f"PRIVATE-SUB-{suffix}"),
    )
    priv_id = priv["Subnet"]["SubnetId"]

    print(f"[+] Sous-réseau public (PUBLIC-SUB-{suffix}) : {pub_id} ({PUBLIC_SUBNET_CIDR})")
    print(f"[+] Sous-réseau privé  (PRIVATE-SUB-{suffix}) : {priv_id} ({PRIVATE_SUBNET_CIDR})")
    return pub_id, priv_id


def create_internet_gateway(ec2, vpc_id: str, suffix: str) -> str:
    """Crée l'Internet Gateway et l'attache au VPC."""
    igw = ec2.create_internet_gateway(
        TagSpecifications=_tags("internet-gateway", f"INTERNET-GATEWAY-{suffix}")
    )
    igw_id = igw["InternetGateway"]["InternetGatewayId"]
    ec2.attach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)
    print(f"[+] Internet Gateway attachée (INTERNET-GATEWAY-{suffix}) : {igw_id}")
    return igw_id


def create_nat_gateway(ec2, public_subnet_id: str, suffix: str) -> tuple[str, str]:
    """Alloue une Elastic IP puis crée la NAT Gateway dans le sous-réseau public."""
    eip = ec2.allocate_address(
        Domain="vpc",
        TagSpecifications=_tags("elastic-ip", f"EIP-NAT-{suffix}"),
    )
    alloc_id = eip["AllocationId"]

    nat = ec2.create_nat_gateway(
        SubnetId=public_subnet_id,
        AllocationId=alloc_id,
        ConnectivityType="public",
        TagSpecifications=_tags("natgateway", f"NAT-GATEWAY-{suffix}"),
    )
    nat_id = nat["NatGateway"]["NatGatewayId"]
    print(f"[*] Création de la NAT Gateway {nat_id} (attente disponibilité)...")
    ec2.get_waiter("nat_gateway_available").wait(NatGatewayIds=[nat_id])
    print(f"[+] NAT Gateway disponible (NAT-GATEWAY-{suffix}) : {nat_id} (EIP: {alloc_id})")
    return nat_id, alloc_id


def configure_route_tables(
    ec2,
    vpc_id: str,
    pub_subnet_id: str,
    priv_subnet_id: str,
    igw_id: str,
    nat_id: str,
    suffix: str,
) -> tuple[str, str]:
    """Crée et associe les tables de routage publique et privée."""
    pub_rt = ec2.create_route_table(
        VpcId=vpc_id,
        TagSpecifications=_tags("route-table", f"PUBLIC-ROOTING-{suffix}"),
    )
    pub_rt_id = pub_rt["RouteTable"]["RouteTableId"]
    ec2.create_route(
        RouteTableId=pub_rt_id,
        DestinationCidrBlock="0.0.0.0/0",
        GatewayId=igw_id,
    )
    ec2.associate_route_table(RouteTableId=pub_rt_id, SubnetId=pub_subnet_id)

    priv_rt = ec2.create_route_table(
        VpcId=vpc_id,
        TagSpecifications=_tags("route-table", f"PRIVATE-ROOTING-{suffix}"),
    )
    priv_rt_id = priv_rt["RouteTable"]["RouteTableId"]
    ec2.create_route(
        RouteTableId=priv_rt_id,
        DestinationCidrBlock="0.0.0.0/0",
        NatGatewayId=nat_id,
    )
    ec2.associate_route_table(RouteTableId=priv_rt_id, SubnetId=priv_subnet_id)

    print(f"[+] Table de routage publique (PUBLIC-ROOTING-{suffix})  : {pub_rt_id} -> {igw_id}")
    print(f"[+] Table de routage privée   (PRIVATE-ROOTING-{suffix}) : {priv_rt_id} -> {nat_id}")
    return pub_rt_id, priv_rt_id


def _replace_default_egress(ec2, sg_id: str, permissions: list[dict]) -> None:
    """Supprime la règle sortante par défaut (0.0.0.0/0 all) et applique celles du TP."""
    ec2.revoke_security_group_egress(
        GroupId=sg_id,
        IpPermissions=[{"IpProtocol": "-1", "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}],
    )
    ec2.authorize_security_group_egress(GroupId=sg_id, IpPermissions=permissions)


def create_security_groups(
    ec2, vpc_id: str, ssh_cidr: str, suffix: str
) -> tuple[str, str]:
    """Crée GPB-<suffix> (public) et GPR-<suffix> (privé) avec les règles du TP1."""
    gpb_name = f"GPB-{suffix}"
    gpr_name = f"GPR-{suffix}"

    gpb = ec2.create_security_group(
        GroupName=gpb_name,
        Description="Public",
        VpcId=vpc_id,
        TagSpecifications=_tags("security-group", gpb_name),
    )
    gpb_id = gpb["GroupId"]

    ec2.authorize_security_group_ingress(
        GroupId=gpb_id,
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [{"CidrIp": ssh_cidr, "Description": "SSH admin ISEN"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTP public"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTPS public"}],
            },
        ],
    )
    _replace_default_egress(
        ec2,
        gpb_id,
        [
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTP sortant"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTPS sortant"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [
                    {"CidrIp": PRIVATE_SUBNET_CIDR, "Description": "Rebond SSH prive"}
                ],
            },
        ],
    )

    gpr = ec2.create_security_group(
        GroupName=gpr_name,
        Description="prive",
        VpcId=vpc_id,
        TagSpecifications=_tags("security-group", gpr_name),
    )
    gpr_id = gpr["GroupId"]

    ec2.authorize_security_group_ingress(
        GroupId=gpr_id,
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "UserIdGroupPairs": [
                    {"GroupId": gpb_id, "Description": f"SSH depuis {gpb_name}"}
                ],
            },
            {
                "IpProtocol": "udp",
                "FromPort": 4789,
                "ToPort": 4789,
                "UserIdGroupPairs": [
                    {
                        "GroupId": gpb_id,
                        "Description": f"Traffic Mirroring VXLAN depuis {gpb_name}",
                    }
                ],
            },
        ],
    )
    _replace_default_egress(
        ec2,
        gpr_id,
        [
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTP via NAT"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "HTTPS via NAT"}],
            },
        ],
    )

    print(f"[+] Security Group public ({gpb_name}) : {gpb_id}")
    print(f"[+] Security Group privé  ({gpr_name}) : {gpr_id}")
    return gpb_id, gpr_id


def _add_nacl_rules(ec2, nacl_id: str, rules: list[dict]) -> None:
    """Ajoute une liste de règles stateless à une NACL."""
    for rule in rules:
        kwargs = {
            "NetworkAclId": nacl_id,
            "RuleNumber": rule["number"],
            "Protocol": rule["protocol"],
            "RuleAction": rule.get("action", "allow"),
            "Egress": rule["egress"],
            "CidrBlock": rule["cidr"],
        }
        if "port_range" in rule:
            kwargs["PortRange"] = rule["port_range"]
        ec2.create_network_acl_entry(**kwargs)


def _associate_nacl_to_subnet(ec2, nacl_id: str, subnet_id: str) -> None:
    """Remplace l'association NACL courante d'un sous-réseau par la nouvelle NACL."""
    resp = ec2.describe_network_acls(
        Filters=[{"Name": "association.subnet-id", "Values": [subnet_id]}]
    )
    for nacl in resp["NetworkAcls"]:
        for assoc in nacl["Associations"]:
            if assoc["SubnetId"] == subnet_id:
                ec2.replace_network_acl_association(
                    AssociationId=assoc["NetworkAclAssociationId"],
                    NetworkAclId=nacl_id,
                )
                return


def configure_nacls(
    ec2,
    vpc_id: str,
    pub_subnet_id: str,
    priv_subnet_id: str,
    ssh_cidr: str,
    suffix: str,
) -> tuple[str, str]:
    """Crée et associe des NACL stateless cohérentes avec les flux du TP1."""
    pub_nacl = ec2.create_network_acl(
        VpcId=vpc_id,
        TagSpecifications=_tags("network-acl", f"PUBLIC-NACL-{suffix}"),
    )
    pub_nacl_id = pub_nacl["NetworkAcl"]["NetworkAclId"]

    # NACL stateless : autorise les flux entrants/sortants + ports éphémères de retour
    # ainsi que le trafic provenant du sous-réseau privé traversant la NAT Gateway.
    _add_nacl_rules(
        ec2,
        pub_nacl_id,
        [
            {"number": 100, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 80, "To": 80}},
            {"number": 110, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 443, "To": 443}},
            {"number": 120, "protocol": "6", "egress": False, "cidr": ssh_cidr, "port_range": {"From": 22, "To": 22}},
            {"number": 130, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 1024, "To": 65535}},
            {"number": 140, "protocol": "-1", "egress": False, "cidr": PRIVATE_SUBNET_CIDR},
            {"number": 150, "protocol": "17", "egress": False, "cidr": VPC_CIDR, "port_range": {"From": 4789, "To": 4789}},
            {"number": 100, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 80, "To": 80}},
            {"number": 110, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 443, "To": 443}},
            {"number": 120, "protocol": "6", "egress": True, "cidr": PRIVATE_SUBNET_CIDR, "port_range": {"From": 22, "To": 22}},
            {"number": 130, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 1024, "To": 65535}},
            {"number": 140, "protocol": "17", "egress": True, "cidr": VPC_CIDR, "port_range": {"From": 4789, "To": 4789}},
        ],
    )
    _associate_nacl_to_subnet(ec2, pub_nacl_id, pub_subnet_id)

    priv_nacl = ec2.create_network_acl(
        VpcId=vpc_id,
        TagSpecifications=_tags("network-acl", f"PRIVATE-NACL-{suffix}"),
    )
    priv_nacl_id = priv_nacl["NetworkAcl"]["NetworkAclId"]

    _add_nacl_rules(
        ec2,
        priv_nacl_id,
        [
            {"number": 100, "protocol": "6", "egress": False, "cidr": PUBLIC_SUBNET_CIDR, "port_range": {"From": 22, "To": 22}},
            {"number": 110, "protocol": "6", "egress": False, "cidr": "0.0.0.0/0", "port_range": {"From": 1024, "To": 65535}},
            {"number": 120, "protocol": "17", "egress": False, "cidr": PUBLIC_SUBNET_CIDR, "port_range": {"From": 4789, "To": 4789}},
            {"number": 100, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 80, "To": 80}},
            {"number": 110, "protocol": "6", "egress": True, "cidr": "0.0.0.0/0", "port_range": {"From": 443, "To": 443}},
            {"number": 120, "protocol": "6", "egress": True, "cidr": PUBLIC_SUBNET_CIDR, "port_range": {"From": 1024, "To": 65535}},
        ],
    )
    _associate_nacl_to_subnet(ec2, priv_nacl_id, priv_subnet_id)

    print(f"[+] NACL publique (PUBLIC-NACL-{suffix})  : {pub_nacl_id} -> {pub_subnet_id}")
    print(f"[+] NACL privée   (PRIVATE-NACL-{suffix}) : {priv_nacl_id} -> {priv_subnet_id}")
    return pub_nacl_id, priv_nacl_id


def configure_traffic_mirroring(
    ec2,
    suffix: str,
    source_eni_id: str | None = None,
    target_eni_id: str | None = None,
) -> dict[str, str | None]:
    """Crée le Traffic Mirror Filter et, si les ENI sont fournies, la Target et la Session."""
    tm_filter = ec2.create_traffic_mirror_filter(
        Description=f"Filtre mirroring {suffix} (HTTP/HTTPS)",
        TagSpecifications=_tags("traffic-mirror-filter", f"TRAFFIC-FILTER-{suffix}"),
    )
    filter_id = tm_filter["TrafficMirrorFilter"]["TrafficMirrorFilterId"]

    for rule_num, port, label in ((100, 80, "HTTP"), (200, 443, "HTTPS")):
        ec2.create_traffic_mirror_filter_rule(
            TrafficMirrorFilterId=filter_id,
            TrafficDirection="ingress",
            RuleNumber=rule_num,
            RuleAction="accept",
            Protocol=6,
            DestinationPortRange={"FromPort": port, "ToPort": port},
            SourceCidrBlock="0.0.0.0/0",
            DestinationCidrBlock="0.0.0.0/0",
            Description=f"{label} entrant",
        )
        ec2.create_traffic_mirror_filter_rule(
            TrafficMirrorFilterId=filter_id,
            TrafficDirection="egress",
            RuleNumber=rule_num,
            RuleAction="accept",
            Protocol=6,
            SourcePortRange={"FromPort": port, "ToPort": port},
            SourceCidrBlock="0.0.0.0/0",
            DestinationCidrBlock="0.0.0.0/0",
            Description=f"{label} sortant",
        )
    print(f"[+] Traffic Mirror Filter créé (TRAFFIC-FILTER-{suffix}) : {filter_id}")

    target_id = None
    session_id = None

    if target_eni_id:
        tm_target = ec2.create_traffic_mirror_target(
            NetworkInterfaceId=target_eni_id,
            Description=f"Cible IDS {suffix}",
            TagSpecifications=_tags("traffic-mirror-target", f"TRAFFIC-TARGET-IDS-{suffix}"),
        )
        target_id = tm_target["TrafficMirrorTarget"]["TrafficMirrorTargetId"]
        print(f"[+] Traffic Mirror Target créée (TRAFFIC-TARGET-IDS-{suffix}) : {target_id} (ENI {target_eni_id})")

    if source_eni_id and target_id:
        tm_session = ec2.create_traffic_mirror_session(
            NetworkInterfaceId=source_eni_id,
            TrafficMirrorTargetId=target_id,
            TrafficMirrorFilterId=filter_id,
            SessionNumber=1,
            Description=f"Session monitoring web -> ids ({suffix})",
            TagSpecifications=_tags(
                "traffic-mirror-session", f"TRAFFIC-MONITORING-WEB-{suffix}"
            ),
        )
        session_id = tm_session["TrafficMirrorSession"]["TrafficMirrorSessionId"]
        print(f"[+] Traffic Mirror Session créée (TRAFFIC-MONITORING-WEB-{suffix}) : {session_id}")
    else:
        print(
            "[!] Traffic Mirror Target/Session non créées : aucune ENI source/cible "
            "fournie (les instances EC2 ne sont pas créées par ce script). "
            "Relancer avec --source-eni <eni-web> --target-eni <eni-ids> si besoin."
        )

    return {"filter_id": filter_id, "target_id": target_id, "session_id": session_id}


def parse_args() -> argparse.Namespace:
    """Analyse les arguments CLI optionnels."""
    parser = argparse.ArgumentParser(
        description="Déploie l'infrastructure réseau AWS du TP1 (VPC, subnets, routes, IGW, NAT, SG, NACL, mirroring)."
    )
    parser.add_argument("--suffix", default=DEFAULT_SUFFIX, help="Suffixe de nommage des ressources (défaut: VPC-TP1)")
    parser.add_argument("--region", default=DEFAULT_REGION, help="Région AWS (défaut: us-east-1)")
    parser.add_argument("--az", default=DEFAULT_AZ, help="Zone de disponibilité (défaut: us-east-1a)")
    parser.add_argument("--ssh-cidr", default=DEFAULT_SSH_CIDR, help="CIDR autorisé en SSH entrant")
    parser.add_argument("--source-eni", default=None, help="ENI source à mettre en miroir (ex: web)")
    parser.add_argument("--target-eni", default=None, help="ENI cible du mirroring (ex: ids)")
    return parser.parse_args()


def main() -> None:
    """Point d'entrée principal du déploiement réseau."""
    args = parse_args()
    suffix = args.suffix
    ec2 = boto3.client("ec2", region_name=args.region)

    try:
        vpc_id = create_vpc(ec2, suffix)
        pub_sub_id, priv_sub_id = create_subnets(ec2, vpc_id, args.az, suffix)
        igw_id = create_internet_gateway(ec2, vpc_id, suffix)
        nat_id, eip_alloc_id = create_nat_gateway(ec2, pub_sub_id, suffix)
        pub_rt_id, priv_rt_id = configure_route_tables(
            ec2, vpc_id, pub_sub_id, priv_sub_id, igw_id, nat_id, suffix
        )
        gpb_id, gpr_id = create_security_groups(ec2, vpc_id, args.ssh_cidr, suffix)
        pub_nacl_id, priv_nacl_id = configure_nacls(
            ec2, vpc_id, pub_sub_id, priv_sub_id, args.ssh_cidr, suffix
        )
        mirror = configure_traffic_mirroring(ec2, suffix, args.source_eni, args.target_eni)

        print(f"\n=== Récapitulatif de l'infrastructure créée ({suffix}) ===")
        print(f"VPC                    : {vpc_id}")
        print(f"Subnet public          : {pub_sub_id}")
        print(f"Subnet privé           : {priv_sub_id}")
        print(f"Internet Gateway       : {igw_id}")
        print(f"NAT Gateway / EIP      : {nat_id} / {eip_alloc_id}")
        print(f"Route table publique   : {pub_rt_id}")
        print(f"Route table privée     : {priv_rt_id}")
        print(f"Security Group public  : {gpb_id}")
        print(f"Security Group privé   : {gpr_id}")
        print(f"NACL publique          : {pub_nacl_id}")
        print(f"NACL privée            : {priv_nacl_id}")
        print(f"Traffic Mirror Filter  : {mirror['filter_id']}")
        if mirror["target_id"]:
            print(f"Traffic Mirror Target  : {mirror['target_id']}")
        if mirror["session_id"]:
            print(f"Traffic Mirror Session : {mirror['session_id']}")
    except ClientError as exc:
        print(f"[ERREUR AWS] {exc}")
        raise


if __name__ == "__main__":
    main()
