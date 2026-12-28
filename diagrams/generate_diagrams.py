#!/usr/bin/env python3
"""Generate editable and publication-ready AWS networking diagrams."""

from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg

ROOT = Path(__file__).resolve().parent

NAVY = "#232F3E"
PURPLE = "#7559C8"
GREEN = "#16803D"
RED = "#B91C1C"
AMBER = "#B45309"
BLUE = "#2563EB"
GRAY = "#64748B"
WHITE = "#FFFFFF"
LIGHT = "#F1F5F9"

W, H = 1440, 1000

for folder in ("source", "svg", "png"):
    (ROOT / folder).mkdir(exist_ok=True)


class Diagram:
    def __init__(self, name, title, subtitle):
        self.name = name
        self.svg = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(W),
            "height": str(H),
            "viewBox": f"0 0 {W} {H}",
        })

        self.mx = ET.Element("mxfile", {"host": "app.diagrams.net"})
        page = ET.SubElement(self.mx, "diagram", {"name": title})
        model = ET.SubElement(page, "mxGraphModel", {
            "page": "1", "pageWidth": str(W),
            "pageHeight": str(H), "grid": "1",
        })
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", {"id": "0"})
        ET.SubElement(self.root, "mxCell", {
            "id": "1", "parent": "0",
        })
        self.counter = 1

        self.rect(0, 0, W, H, WHITE, WHITE)
        self.rect(0, 0, W, 145, NAVY, NAVY)
        self.text(50, 25, 1340, 48, title, 36, WHITE, True)
        self.text(50, 82, 1340, 38, subtitle, 21, "#CBD5E1")
        self.rect(50, 920, 1340, 2, GRAY, GRAY)
        self.text(
            50, 937, 1340, 36,
            "Bangaly Kaba | AWS TGW Network Resilience Lab | v0.2.0",
            19, GRAY
        )

    def cell(self, x, y, w, h, value, style):
        self.counter += 1
        cell = ET.SubElement(self.root, "mxCell", {
            "id": str(self.counter),
            "value": value,
            "style": style,
            "vertex": "1",
            "parent": "1",
        })
        ET.SubElement(cell, "mxGeometry", {
            "x": str(x), "y": str(y),
            "width": str(w), "height": str(h),
            "as": "geometry",
        })

    def rect(self, x, y, w, h, fill, stroke, radius=0):
        ET.SubElement(self.svg, "rect", {
            "x": str(x), "y": str(y),
            "width": str(w), "height": str(h),
            "rx": str(radius),
            "fill": fill, "stroke": stroke,
            "stroke-width": "2",
        })
        self.cell(x, y, w, h, "",
                  f"rounded={int(radius > 0)};"
                  f"fillColor={fill};strokeColor={stroke};"
                  "strokeWidth=2;")

    def text(self, x, y, w, h, value,
             size=24, color=NAVY, bold=False):
        lines = value.split("\n")
        step = size * 1.3
        start = y + h / 2 - (len(lines) - 1) * step / 2
        for i, line in enumerate(lines):
            node = ET.SubElement(self.svg, "text", {
                "x": str(x + w / 2),
                "y": str(start + i * step + size * .34),
                "text-anchor": "middle",
                "font-family": "DejaVu Sans",
                "font-size": str(size),
                "font-weight": "bold" if bold else "normal",
                "fill": color,
            })
            node.text = line

        self.cell(x, y, w, h, value,
                  "text;html=0;align=center;"
                  "verticalAlign=middle;whiteSpace=wrap;"
                  f"fontSize={size};fontColor={color};"
                  f"fontStyle={int(bold)};"
                  "fontFamily=DejaVu Sans;"
                  "strokeColor=none;fillColor=none;")

    def box(self, x, y, w, h, title, body,
            color=NAVY, size=23):
        self.rect(x, y, w, h, LIGHT, color, 12)
        self.rect(x, y, w, 52, color, color, 10)
        self.text(x+8, y+4, w-16, 44,
                  title, size, WHITE, True)
        self.text(x+12, y+58, w-24, h-66,
                  body, size-2, NAVY)

    def arrow(self, x1, y1, x2, y2,
              color=GRAY, dashed=False):
        import math

        attrs = {
            "x1": str(x1), "y1": str(y1),
            "x2": str(x2), "y2": str(y2),
            "stroke": color, "stroke-width": "4",
        }
        if dashed:
            attrs["stroke-dasharray"] = "12 8"
        ET.SubElement(self.svg, "line", attrs)

        angle = math.atan2(y2-y1, x2-x1)
        points = [(x2, y2)]
        for offset in (-0.5, 0.5):
            points.append((
                x2-17*math.cos(angle+offset),
                y2-17*math.sin(angle+offset),
            ))
        ET.SubElement(self.svg, "polygon", {
            "points": " ".join(f"{x},{y}" for x,y in points),
            "fill": color,
        })

        self.counter += 1
        edge = ET.SubElement(self.root, "mxCell", {
            "id": str(self.counter),
            "edge": "1", "parent": "1",
            "style": (
                f"strokeColor={color};strokeWidth=4;"
                f"dashed={int(dashed)};endArrow=block;"
            ),
        })
        geo = ET.SubElement(edge, "mxGeometry", {
            "relative": "1", "as": "geometry",
        })
        for x, y, role in (
            (x1, y1, "sourcePoint"),
            (x2, y2, "targetPoint"),
        ):
            ET.SubElement(geo, "mxPoint", {
                "x": str(x), "y": str(y), "as": role,
            })

    def note(self, value, y=820, color=BLUE):
        self.rect(50, y, 1340, 76, LIGHT, color, 8)
        self.text(65, y+4, 1310, 68,
                  value, 21, color, True)

    def save(self):
        svg = ROOT / "svg" / f"{self.name}.svg"
        png = ROOT / "png" / f"{self.name}.png"
        source = ROOT / "source" / f"{self.name}.drawio"

        ET.ElementTree(self.svg).write(
            svg, encoding="utf-8", xml_declaration=True
        )
        ET.ElementTree(self.mx).write(
            source, encoding="utf-8", xml_declaration=True
        )
        cairosvg.svg2png(
            url=str(svg), write_to=str(png),
            output_width=W*2, output_height=H*2,
        )
        print(f"PASS: {self.name} — SVG, PNG, Draw.io")


# FIGURE 01 — Reference architecture

d = Diagram(
    "01-reference-architecture",
    "AWS Transit Gateway — Reference Architecture",
    "eu-west-1 | Single AZ | Default TGW association and propagation disabled"
)

for x, name, prefix in (
    (50, "Production VPC", "10.10"),
    (510, "Development VPC", "10.20"),
    (970, "Simulated On-prem VPC", "10.100"),
):
    d.box(
        x, 180, 420, 230, name,
        f"VPC: {prefix}.0.0/16\n"
        f"Subnet: {prefix}.1.0/24\n"
        f"EC2: {prefix}.1.10\n"
        "ICMP + HTTP TCP/8080",
        GREEN, 23
    )
    d.arrow(x+210, 410, x+210, 490, PURPLE)
    d.text(x+220, 425, 190, 36, "VPC attachment", 17)

d.rect(50, 490, 1340, 280, LIGHT, PURPLE, 12)
d.rect(50, 490, 1340, 52, PURPLE, PURPLE, 10)
d.text(60, 494, 1320, 44,
       "AWS Transit Gateway", 28, WHITE, True)

d.box(75, 560, 630, 185, "Spokes Route Table",
      "Associated: Prod + Dev\n"
      "Propagated: 10.100.0.0/16 -> On-prem",
      PURPLE, 24)

d.box(735, 560, 630, 185, "Shared Route Table",
      "Associated: On-prem\n"
      "Propagated: 10.10.0.0/16 -> Prod\n"
      "Propagated: 10.20.0.0/16 -> Dev",
      PURPLE, 24)

d.note(
    "Each VPC: local CIDR + 10.0.0.0/8 via TGW + 0.0.0.0/0 via IGW\n"
    "SSM uses outbound internet access; no public inbound SSH."
)
d.save()


# FIGURE 02 — Baseline connectivity

d = Diagram(
    "02-baseline-traffic-flow",
    "Baseline — Connectivity with Boundaries",
    "Observed results | ICMP and HTTP TCP/8080"
)

labels = ["Production", "Development", "On-premises"]
d.text(350, 150, 1000, 35, "DESTINATION", 19, GRAY, True)
d.text(50, 190, 270, 55, "SOURCE", 19, GRAY, True)

for j, label in enumerate(labels):
    d.text(350+j*340, 190, 320, 55,
           label, 25, NAVY, True)

for i, label in enumerate(labels):
    y = 260+i*155
    d.text(50, y, 270, 125, label, 26, NAVY, True)

    for j in range(3):
        x = 350+j*340
        same = i == j
        blocked = {i,j} == {0,1}
        color = GRAY if same else RED if blocked else GREEN
        status = (
            "NOT TESTED" if same else
            "DENY\nICMP + HTTP" if blocked else
            "ALLOW\nICMP + HTTP"
        )
        d.rect(x, y, 320, 125, color, color, 10)
        d.text(x+8, y+8, 304, 109,
               status, 26, WHITE, True)

d.note(
    "6 directional flows | 12 assertions | 8 allowed | 4 denied\n"
    "All observed outcomes matched the baseline policy."
)
d.save()


# FIGURE 03 — Missing return path

d = Diagram(
    "03-missing-return-path",
    "Failure 01 — The Missing Return Path",
    "Observed: forward packets arrive, but the client receives no response"
)

d.box(50, 210, 390, 180, "Production EC2",
      "10.10.1.10\nPing loss: 100%\nHTTP timeout", BLUE)

d.box(525, 210, 390, 180, "Transit Gateway",
      "Forward route available\nSpokes -> On-prem", PURPLE)

d.box(1000, 210, 390, 180, "On-prem EC2",
      "10.100.1.10\nRequests observed\nReplies emitted", GREEN)

d.arrow(440, 290, 525, 290, GREEN)
d.arrow(915, 290, 1000, 290, GREEN)

d.text(50, 415, 1340, 55,
       "FORWARD PATH — ICMP requests and TCP SYN reach destination",
       24, GREEN, True)

d.arrow(1195, 390, 1195, 405, RED, True)
d.arrow(1195, 405, 245, 405, RED, True)
d.text(50, 475, 1340, 30,
       "RETURN PATH — replies emitted but not received by client",
       21, RED, True)

d.box(50, 515, 640, 210, "Fault injection",
      "Delete 10.0.0.0/8 -> TGW\n"
      "from the On-prem VPC route table.\n"
      "The intended return path is lost.",
      RED, 25)

d.box(750, 515, 640, 210, "Packet-level evidence",
      "Echo replies and SYN-ACKs emitted.\n"
      "No completed TCP handshake.\n"
      "Exact downstream drop point not established.",
      AMBER, 25)

d.note(
    "Recovery: restore the VPC route to TGW, then retest both protocols.\n"
    "Observed: baseline restored — 12/12 assertions matched.",
    color=GREEN
)
d.save()


# FIGURE 04 — Longest prefix match

d = Diagram(
    "04-longest-prefix-blackhole",
    "Failure 02 — When a More-Specific Route Wins",
    "Destination: 10.100.1.10 | Transit Gateway Spokes route table"
)

d.box(50, 180, 1340, 120, "Packet destination",
      "10.100.1.10 matches both prefixes below.", BLUE, 26)

d.arrow(400, 300, 400, 375, GRAY)
d.arrow(1040, 300, 1040, 375, RED)

d.box(50, 375, 640, 220, "10.100.0.0/16",
      "Propagated route\n"
      "Target: On-prem attachment\n"
      "MATCH — less specific",
      PURPLE, 29)

d.box(750, 375, 640, 220, "10.100.1.0/24",
      "Static blackhole route\n"
      "Target: discard\n"
      "MATCH — longest prefix wins",
      RED, 29)

d.arrow(1070, 595, 1070, 640, RED)

d.box(750, 640, 640, 140, "Selected route: BLACKHOLE",
      "The /24 takes precedence over the /16.",
      RED, 24)

d.text(60, 630, 620, 140,
       "Observed: ping and HTTP failed.\n"
       "No packets displayed in destination capture.\n"
       "Capture counters limit stronger conclusions.",
       21, NAVY)

d.note(
    "Recovery: delete the /24 blackhole and verify route removal.\n"
    "Observed: baseline restored — 12/12 assertions matched.",
    color=GREEN
)
d.save()


# FIGURE 05 — Unintended propagation

d = Diagram(
    "05-unintended-propagation",
    "Failure 03 — Breaking Network Segmentation",
    "Two unintended propagations remove the intended routing isolation"
)

d.box(50, 190, 640, 320, "BEFORE — Spokes route table",
      "10.100.0.0/16 -> On-prem\n\n"
      "No route to Production CIDR\n"
      "No route to Development CIDR\n\n"
      "Prod <-> Dev: DENY",
      GREEN, 25)

d.box(750, 190, 640, 320, "AFTER — Spokes route table",
      "10.100.0.0/16 -> On-prem\n"
      "10.10.0.0/16 -> Prod\n"
      "10.20.0.0/16 -> Dev\n\n"
      "Prod <-> Dev: ALLOW",
      AMBER, 25)

d.arrow(690, 350, 750, 350, AMBER)

d.box(50, 565, 640, 200, "Fault injection",
      "Enable Prod and Dev propagation\n"
      "into the Spokes route table.\n"
      "Associations remain unchanged.",
      PURPLE, 24)

d.box(750, 565, 640, 200, "Observed security impact",
      "4 previously blocked tests now succeed.\n"
      "All 12 ICMP and HTTP tests succeed.\n"
      "Intended isolation is lost.",
      RED, 24)

d.note(
    "Recovery: disable both unintended propagations.\n"
    "Observed: baseline restored — 8 allowed and 4 denied.",
    color=GREEN
)
d.save()


# FIGURE 06 — Security group and recovery

d = Diagram(
    "06-security-group-terraform-recovery",
    "Failure 04 — When Ping Works but HTTP Fails",
    "Distinguishing routing, security policy and application health"
)

d.box(50, 180, 420, 220, "Network reachability",
      "ICMP: SUCCESS\nHTTP TCP/8080: TIMEOUT\n"
      "From Production to On-prem",
      BLUE, 23)

d.box(510, 180, 420, 220, "Security policy",
      "ICMP ingress retained\n"
      "TCP/8080 ingress removed\n"
      "Application traffic blocked",
      RED, 23)

d.box(970, 180, 420, 220, "Local application",
      "systemd: active\n"
      "TCP/8080: listening\n"
      "Local HTTP: 200 OK",
      GREEN, 23)

d.arrow(470, 290, 510, 290, GRAY)
d.arrow(930, 290, 970, 290, GRAY)

d.box(50, 500, 420, 250, "Detect drift",
      "terraform plan\n\n"
      "1 to add\n0 to change\n0 to destroy",
      PURPLE, 25)

d.box(510, 500, 420, 250, "Restore policy",
      "terraform apply\n\n"
      "Recreate TCP/8080\n"
      "ingress rule",
      PURPLE, 25)

d.box(970, 500, 420, 250, "Validate recovery",
      "12/12 assertions matched\n\n"
      "Final Terraform plan:\n"
      "No changes",
      GREEN, 25)

d.arrow(470, 625, 510, 625, PURPLE)
d.arrow(930, 625, 970, 625, GREEN)

d.note(
    "Lesson: successful ICMP does not prove application reachability.\n"
    "Check routing, security controls and application health separately."
)
d.save()


# FIGURE 07 — Learning methodology

d = Diagram(
    "07-network-resilience-learning-loop",
    "The Network Resilience Learning Loop",
    "A practical framework for controlled network experimentation"
)

steps = [
    (50, 190, "01 — BUILD",
     "Deploy the architecture.\nValidate expected connectivity.", BLUE),
    (510, 190, "02 — BREAK",
     "Inject one controlled fault.\nRecord the configuration change.", RED),
    (970, 190, "03 — OBSERVE",
     "Collect routes, test results\nand packet-level evidence.", AMBER),
    (970, 525, "04 — UNDERSTAND",
     "Compare hypotheses\nwith observed evidence.", PURPLE),
    (510, 525, "05 — RESTORE",
     "Reverse the fault or\nreconcile infrastructure drift.", GREEN),
    (50, 525, "06 — VALIDATE",
     "Retest allowed and denied flows.\nConfirm the baseline.", GREEN),
]

for x, y, title, body, color in steps:
    d.box(x, y, 420, 205, title, body, color, 23)

d.arrow(470, 290, 510, 290, BLUE)
d.arrow(930, 290, 970, 290, RED)
d.arrow(1180, 395, 1180, 525, AMBER)
d.arrow(970, 625, 930, 625, PURPLE)
d.arrow(510, 625, 470, 625, GREEN)
d.arrow(260, 525, 260, 395, GREEN)

d.text(350, 425, 740, 65,
       "EVIDENCE BEFORE ASSUMPTIONS",
       28, NAVY, True)

d.note(
    "Build it. Break it. Understand it. Share it.\n"
    "4 controlled failures | 8 validation runs | 96/96 expected outcomes"
)
d.save()

print("\nGeneration complete: 7 diagrams, 21 graphical files.")
