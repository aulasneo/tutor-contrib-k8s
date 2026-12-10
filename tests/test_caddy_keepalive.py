"""Check Caddy keepalive patch rendering and its opt-out values."""

from pathlib import Path
import unittest

import jinja2
import yaml
from tutor import hooks

from tutork8s.plugin import configure_lms_keepalive


class CaddyKeepaliveTests(unittest.TestCase):
    def test_keepalive_patch(self):
        caddyfile = '''(proxy) {
    reverse_proxy {args.0} {
    }
}
import proxy "lms:8000"
import proxy "cms:8000"
'''
        env = jinja2.Environment(
            loader=jinja2.DictLoader({"apps/caddy/Caddyfile": caddyfile}),
            undefined=jinja2.StrictUndefined,
        )
        env.filters["k8s_lms_keepalive"] = configure_lms_keepalive
        template = env.from_string(
            (Path(__file__).resolve().parents[1] / "tutork8s/patches/kustomization-patches").read_text()
        )
        defaults = dict(hooks.Filters.CONFIG_DEFAULTS.iterate())
        self.assertEqual(defaults["K8S_CADDY_LMS_KEEPALIVE"], "10s")
        defaults.update(LMS_HOST="lms.example.com", CMS_HOST="cms.example.com",
                        K8S_LMS_INGRESS_PROXY_BODY_SIZE="", K8S_CMS_INGRESS_PROXY_BODY_SIZE="")
        self.assertIs(defaults["K8S_CADDY_ASSET_RETRIES"], False)
        for value in ("10s", "off", 0, "0", None, "None", ""):
            with self.subTest(value=value):
                config = dict(defaults, K8S_CADDY_LMS_KEEPALIVE=value)
                patches = yaml.safe_load(template.render(config))
                if value in ("10s", "off"):
                    rendered = patches[0]["patch"]
                    self.assertEqual(rendered.count(f"keepalive {value}"), 2)
                    self.assertNotIn("lb_retries", rendered)
                    self.assertIn('import proxy "lms:8000" {', rendered)
                    self.assertIn('import proxy "cms:8000" {', rendered)
                else:
                    self.assertIsNone(patches)

                config["K8S_CADDY_ASSET_RETRIES"] = {
                    "retries": 2,
                    "interval": "100ms",
                }
                patch = yaml.safe_load(template.render(config))[0]["patch"]
                rendered = yaml.safe_load(patch)[0]["value"]
                retry_block = """        lb_retries 2
        lb_try_interval 100ms
        lb_retry_match {
            method GET HEAD
        }"""
                self.assertEqual(rendered.count(retry_block), 2)
                if value in ("10s", "off"):
                    self.assertEqual(rendered.count(f"keepalive {value}"), 2)
                else:
                    self.assertNotIn("transport http", rendered)

                config["K8S_CADDY_ASSET_RETRIES"] = True
                boolean_patch = yaml.safe_load(template.render(config))[0]["patch"]
                boolean_rendered = yaml.safe_load(boolean_patch)[0]["value"]
                self.assertEqual(boolean_rendered.count("lb_retries 1"), 2)
                self.assertEqual(boolean_rendered.count("lb_try_interval 50ms"), 2)
