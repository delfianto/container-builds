"""Regression coverage for authenticated and local ComfyUI release discovery."""

import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

spec = importlib.util.spec_from_file_location(
    "resolve_comfy_ref", Path(__file__).resolve().parents[1] / "resolve-comfy-ref.py"
)
assert spec is not None and spec.loader is not None
resolver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(resolver)

REPOSITORY = "https://github.com/Comfy-Org/ComfyUI.git"
RELEASE_URL = "https://api.github.com/repos/Comfy-Org/ComfyUI/releases/latest"


class ResolveRefTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {}, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.urlopen = patch.object(resolver.urllib.request, "urlopen")
        self.open = self.urlopen.start()
        self.addCleanup(self.urlopen.stop)
        self.response = self.open.return_value.__enter__.return_value
        self.response.read.return_value = json.dumps(
            {"tag_name": "v0.49.0", "draft": False, "prerelease": False}
        ).encode()

    def test_uses_bearer_token_in_ci(self):
        os.environ["GH_TOKEN"] = "mock-ci-token"
        self.assertEqual(resolver.resolve_ref(REPOSITORY, "latest-stable"), "v0.49.0")
        request = self.open.call_args.args[0]
        self.assertEqual(request.full_url, RELEASE_URL)
        self.assertEqual(request.get_header("Authorization"), "Bearer mock-ci-token")
        self.assertEqual(self.open.call_args.kwargs["timeout"], 20)

    def test_local_lookup_without_token(self):
        self.assertEqual(resolver.resolve_ref(REPOSITORY, "latest-stable"), "v0.49.0")
        request = self.open.call_args.args[0]
        self.assertIsNone(request.get_header("Authorization"))

    def test_explicit_ref_does_not_query_github(self):
        os.environ["GH_TOKEN"] = "mock-ci-token"
        self.assertEqual(resolver.resolve_ref(REPOSITORY, "v0.49.0"), "v0.49.0")
        self.open.assert_not_called()

    def test_rejects_non_github_repository(self):
        os.environ["GH_TOKEN"] = "mock-ci-token"
        with self.assertRaises(ValueError):
            resolver.resolve_ref("https://example.com/ComfyUI", "latest-stable")
        self.open.assert_not_called()

    def test_rejects_unstable_or_missing_release(self):
        for release in (
            {"tag_name": "v0.49.0", "draft": True},
            {"tag_name": "v0.49.0", "prerelease": True},
            {"tag_name": ""},
            {},
        ):
            with self.subTest(release=release):
                self.response.read.return_value = json.dumps(release).encode()
                with self.assertRaises(ValueError):
                    resolver.resolve_ref(REPOSITORY, "latest-stable")

    def test_rate_limit_is_not_treated_as_success(self):
        self.open.side_effect = HTTPError(RELEASE_URL, 403, "rate limit exceeded", {}, None)
        with self.assertRaises(HTTPError):
            resolver.resolve_ref(REPOSITORY, "latest-stable")


if __name__ == "__main__":
    unittest.main()
