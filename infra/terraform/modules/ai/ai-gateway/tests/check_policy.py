"""Exercise the template offline. No Azure identity or provider is required."""
from pathlib import Path
from string import Template
import unittest
from xml.etree import ElementTree


class PolicyContract(unittest.TestCase):
    def setUp(self):
        raw = (Path(__file__).resolve().parents[1] / "policy.xml.tftpl").read_text()
        self.xml = Template(raw).substitute(
            client_id="one-app", tenant_id="tenant", audience="audience", counter="api-client",
            host="lab.openai.azure.com", deployment="analyst", api_version="2024-10-21",
            rate=2, quota=5,
        )
        self.root = ElementTree.fromstring(self.xml)
        self.inbound = self.root.find("inbound")

    def test_aig_std_008_inherit_once_before_local_controls(self):
        self.assertEqual([n.tag for n in self.root], ["inbound", "backend", "outbound", "on-error"])
        for section in self.root:
            self.assertEqual(section[0].tag, "base")
            self.assertEqual(len(section.findall("base")), 1)
            if section.tag != "inbound":
                self.assertEqual(len(section), 1)
        self.assertEqual([n.tag for n in self.inbound if n.tag != "set-header"], [
            "base", "validate-azure-ad-token", "rate-limit-by-key", "quota-by-key",
            "set-backend-service", "rewrite-uri", "authentication-managed-identity", "emit-metric",
        ])

    def test_aig_std_002_required_identity(self):
        token = self.inbound.find("validate-azure-ad-token")
        self.assertEqual(token.get("tenant-id"), "tenant")
        self.assertEqual(token.get("header-name"), "Authorization")
        self.assertEqual(token.get("failed-validation-httpcode"), "401")
        self.assertEqual([a.text for a in token.findall("client-application-ids/application-id")], ["one-app"])
        self.assertEqual([a.text for a in token.findall("audiences/audience")], ["audience"])
        claims = {n.get("name"): [v.text for v in n] for n in token.find("required-claims")}
        self.assertEqual(claims, {"idtyp": ["app"], "roles": ["AI.Invoke"]})

    def test_aig_std_003_no_forwarded_credentials_or_override(self):
        headers = self.inbound.findall("set-header")
        self.assertEqual(list(self.inbound)[4:-4], headers)
        self.assertTrue(all(h.get("exists-action") == "delete" for h in headers))
        self.assertEqual({h.get("name").lower() for h in headers}, {
            "api-key", "ocp-apim-subscription-key", "cookie", "x-policy-id",
            "ocp-apim-trace", "apim-debug-authorization",
        })
        self.assertEqual(self.inbound.find("authentication-managed-identity").attrib, {
            "resource": "https://cognitiveservices.azure.com", "ignore-error": "false",
        })

    def test_aig_std_004_secure_transport_and_no_local_logging(self):
        backend = self.inbound.find("set-backend-service")
        self.assertTrue(backend.get("base-url").startswith("https://"))
        self.assertEqual(self.inbound.find("rewrite-uri").get("copy-unmatched-params"), "false")
        for node in self.root.iter():
            self.assertNotIn(node.tag, {"trace", "log-to-eventhub", "send-request", "send-one-way-request"})
        self.assertNotIn(".body", self.xml.lower())

    def test_aig_std_005_pinned_route(self):
        self.assertEqual(self.inbound.find("set-backend-service").attrib, {"base-url": "https://lab.openai.azure.com"})
        self.assertEqual(self.inbound.find("rewrite-uri").attrib, {
            "template": "/openai/deployments/analyst/chat/completions?api-version=2024-10-21",
            "copy-unmatched-params": "false",
        })

    def test_aig_std_007_no_payload_telemetry(self):
        metric = self.inbound.find("emit-metric")
        self.assertEqual(metric.attrib, {"name": "AdmittedRequests", "value": "1", "namespace": "ModelAccess"})
        self.assertEqual([d.attrib for d in metric], [{"name": "API ID"}])
        self.assertNotIn("context.", self.xml)

    def test_aig_std_011_two_independent_windows(self):
        for tag, limit, seconds, suffix in [
            ("rate-limit-by-key", "2", "60", "rate"), ("quota-by-key", "5", "86400", "quota")
        ]:
            self.assertEqual(self.inbound.find(tag).attrib, {
                "calls": limit, "renewal-period": seconds, "counter-key": "api-client-" + suffix,
            })


if __name__ == "__main__":
    unittest.main()
