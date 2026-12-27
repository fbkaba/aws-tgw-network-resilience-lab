# Breaking the Network to Understand It: A Hands-on AWS Transit Gateway Journey

*Building, breaking, and troubleshooting a segmented network on AWS — one routing decision at a time.*

**Bangaly Kaba | Architect & Technical Leader**

## Beyond a working network
In my previous article, *Four re:Invents, Two Golden Jackets: Beyond the Gold*, I reflected on continuous learning and the importance of sharing knowledge with the AWS community. This article takes that commitment in a technical direction.

As an architect and technical leader working in financial services, I am particularly interested in the relationship between connectivity, segmentation and resilience. A successful deployment is only the beginning. Can we explain why traffic flows, why it stops, and how to restore the intended behavior without compromising isolation?

## 1. Architecture and reproducibility
The lab uses three VPCs: Production (10.10.0.0/16), Development (10.20.0.0/16), and simulated on-premises (10.100.0.0/16). Two Transit Gateway route tables separate spoke traffic from shared-network traffic. Production and Development must reach the shared network but not each other directly.

[FIGURE 1: architecture]

Terraform defines the infrastructure. EC2 instances expose a simple HTTP endpoint on port 8080; Systems Manager provides administration without public SSH ingress. The simulated on-premises environment is another VPC, not a real VPN or BGP connection. The single-AZ design is educational, not a production reference architecture.

Source code: [GITHUB URL AND TESTED RELEASE]

## 2. Establishing the baseline
A baseline turns troubleshooting into a controlled experiment. I use ICMP and HTTP tests in both directions for every pair of networks. The expected matrix permits four directional flows to or from the shared network and denies the two direct spoke-to-spoke flows.

[RESULT 1: actual six-direction matrix, ICMP and HTTP]

[FIGURE 2: baseline and TGW routing evidence]

## 3. Experiment: the missing return path
Removing the shared VPC's private route to Transit Gateway breaks the intended return path. The default internet gateway route remains, but it does not provide the required private connectivity. A timeout alone cannot establish that the request reached the destination; packet capture can provide that additional evidence.

[RESULT 2: observed behavior, packet evidence if collected, restoration and retest]

[FIGURE 3: route change and test output]

The lesson: validate both directions of a flow, not only the source route table.

## 4. Experiment: when a more specific route wins
A blackhole route for 10.100.1.0/24 is introduced into the spokes table alongside the propagated 10.100.0.0/16 route. Longest prefix match selects the /24 for traffic to the shared test instance, even though the broader route remains present.

[RESULT 3: actual route selection, connectivity and recovery]

[FIGURE 4: blackhole route and test output]

An available attachment and an active route are not sufficient evidence of reachability.

## 5. Experiment: breaking segmentation
Failures are not always about losing connectivity. Gaining connectivity that should never exist can be equally important. Enabling both spoke propagations in the spokes route table introduces routes that the baseline intentionally excludes.

[RESULT 4: before/after reachability, route evidence and restored isolation]

[FIGURE 5: propagation and connectivity evidence]

Route propagation is an architectural decision with security consequences. Routing isolation should complement, not replace, other security controls.

## 6. Experiment: routing works, but HTTP does not
Removing the shared instance's TCP/8080 ingress rule while preserving ICMP separates network reachability from application connectivity. Terraform provides a way to inspect the managed configuration drift and restore the missing rule.

[RESULT 5: observed ICMP/HTTP behavior, Terraform plan and recovery]

[FIGURE 6: ping versus HTTP and Terraform drift]

Successful ICMP tests do not establish that an application is reachable.

## 7. A systematic troubleshooting framework
1. Define source, destination, protocol and port.
2. Verify the source VPC route.
3. Inspect the ingress attachment association and Transit Gateway route selection.
4. Verify the return path.
5. Review security groups, network ACLs and host controls.
6. Verify the application and listening port.
7. Restore the baseline and retest connectivity and isolation.

[RESULT 6: final matrix, remaining drift checks and cleanup outcome]

## Final thoughts
Certifications provide a valuable foundation, but hands-on experimentation helps connect individual networking concepts into a practical troubleshooting methodology. The ability to build a network matters. The ability to explain its behavior, diagnose its failures and share those lessons matters just as much.

This lab is designed as a starting point for anyone exploring Transit Gateway or preparing for AWS Advanced Networking – Specialty. A future iteration could introduce Site-to-Site VPN, BGP and redundant paths.

Build it. Break it. Understand it. Share it.

**GitHub:** [GITHUB URL]

**Previous article:** [DATAJAMMERS ARTICLE URL]

## References
- https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html
- https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html
- https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html
- https://registry.terraform.io/providers/hashicorp/aws/latest/docs

## Experimental results and blast radius (move before Final thoughts at publication)
[INSERT actual ICMP/HTTP matrix for all scenarios and recovery intervals from evidence/results/EXPERIMENTS.md. Explain that timings include test and polling overhead and are not AWS SLAs.]
The return-path and blackhole faults are expected to disrupt shared-network connectivity while preserving direct spoke isolation. The propagation fault is expected to violate isolation without interrupting existing allowed flows. The security-group fault is expected to block new HTTP connections toward the shared endpoint while preserving ICMP and outbound shared-to-spoke HTTP. These are hypotheses until validated.

## Cost, security and limitations
[INSERT actual resource lifetime, region-specific estimated cost or verified billing after reporting delay, and cleanup evidence.]
The single-AZ lab uses public IPv4 for outbound management connectivity, without public inbound SSH or HTTP. Broad private ingress is intentional for isolating routing behavior in this sandbox; it is not a production security recommendation. The simulated on-premises VPC does not demonstrate VPN or BGP. Packet capture at a guest does not establish the exact AWS internal drop location.
