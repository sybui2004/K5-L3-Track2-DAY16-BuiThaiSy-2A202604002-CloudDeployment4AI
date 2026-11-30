import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LAB = "day16-test-student"
OWNER = "a" * 32
AWS_ACCOUNT = "123456789012"
PROJECT = "test-day16-project"

MOCK = r'''#!/usr/bin/env python3
import os
import sys
from pathlib import Path

args = sys.argv[1:]
mode = os.environ["MOCK_MODE"]
with Path(os.environ["MOCK_LOG"]).open("a") as log:
    print(" ".join(args), file=log)
if "get-caller-identity" in args:
    print("123456789012")
elif "describe-stacks" in args:
    if mode == "missing":
        print("An error occurred (ValidationError): Stack with id day16-test-student does not exist", file=sys.stderr)
        sys.exit(1)
    print("b" * 32)
elif "describe-parameters" in args:
    print("None")
elif "describe" in args:
    if mode == "denied" and "repositories" in args:
        print("ERROR: (gcloud.artifacts.repositories.describe) PERMISSION_DENIED: access denied", file=sys.stderr)
        sys.exit(1)
    if mode == "foreign" and "repositories" in args:
        print("b" * 32)
    elif mode == "matching":
        print(("day16-owner:" if "service-accounts" in args else "") + "a" * 32)
    else:
        if "services" in args:
            print("ERROR: (gcloud.run.services.describe) Cannot find service [day16-test-student]", file=sys.stderr)
        else:
            print("ERROR: (gcloud.artifacts.repositories.describe) NOT_FOUND: Requested entity was not found.", file=sys.stderr)
        sys.exit(1)
'''


class CleanupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for subdirectory in ("aws", "gcp", "app", "scripts", "bin"):
            (self.root / subdirectory).mkdir()
        for filename in ("aws/lab.sh", "gcp/lab.sh", "scripts/lab_state.sh", "app/read_key.py"):
            shutil.copy2(ROOT / filename, self.root / filename)
        for tool in ("aws", "gcloud"):
            mock = self.root / "bin" / tool
            mock.write_text(MOCK)
            mock.chmod(0o755)
        self.log = self.root / "calls"

    def run_lab(self, cloud, action, mode="missing"):
        env = os.environ.copy()
        env.update(
            PATH=f"{self.root / 'bin'}{os.pathsep}{env['PATH']}",
            LAB_NAME=LAB,
            AWS_REGION="us-east-1",
            GCP_PROJECT=PROJECT,
            GCP_REGION="us-central1",
            GCP_KEY_STORE="secret",
            MOCK_LOG=str(self.log),
            MOCK_MODE=mode,
        )
        for variable in ("AWS_LLM_SECRET_ARN", "AWS_OPENROUTER_SECRET_ARN", "LLM_PROVIDER", "LLM_MODEL"):
            env.pop(variable, None)
        return subprocess.run(
            ["bash", str(self.root / cloud / "lab.sh"), action],
            env=env, capture_output=True, text=True, check=False,
        )

    def save_receipt(self, cloud):
        scope = f"{AWS_ACCOUNT}/us-east-1" if cloud == "aws" else f"{PROJECT}/us-central1"
        receipt = self.root / cloud / ".states/cli" / scope / f"{LAB}.owner"
        receipt.parent.mkdir(parents=True)
        receipt.write_text(f"{OWNER}\n")
        if cloud == "gcp":
            receipt.with_suffix(".owner.secret").touch()

    def reject_cleanup(self, result, error):
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(error, result.stderr)
        self.assertNotIn("cleanup_ok", result.stdout)
        self.assertNotIn(" delete", self.log.read_text() if self.log.exists() else "")

    def test_aws_deploy_requires_student_secret(self):
        for action in ("deploy", "deploy-tf"):
            with self.subTest(action=action):
                result = self.run_lab("aws", action)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("create-secret", result.stderr)
                self.assertFalse(self.log.exists())

    def test_terraform_cleanup_requires_original_state(self):
        for cloud in ("aws", "gcp"):
            with self.subTest(cloud=cloud):
                self.reject_cleanup(self.run_lab(cloud, "destroy-tf"), "No Terraform state")

    def test_cli_cleanup_requires_original_receipt(self):
        for cloud in ("aws", "gcp"):
            with self.subTest(cloud=cloud):
                self.reject_cleanup(self.run_lab(cloud, "destroy"), "No CLI lab receipt")

    def test_other_runs_resources_are_not_deleted(self):
        for cloud in ("aws", "gcp"):
            with self.subTest(cloud=cloud):
                self.save_receipt(cloud)
                self.reject_cleanup(self.run_lab(cloud, "destroy", "foreign"), "another lab run")

    def test_gcp_distinguishes_permission_denied_from_not_found(self):
        self.save_receipt("gcp")
        self.reject_cleanup(self.run_lab("gcp", "destroy", "denied"), "PERMISSION_DENIED")

    def test_confirmed_absence_is_success(self):
        for cloud in ("aws", "gcp"):
            with self.subTest(cloud=cloud):
                self.save_receipt(cloud)
                result = self.run_lab(cloud, "destroy")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"cleanup_ok lab={LAB}", result.stdout)
                self.assertNotIn(" delete", self.log.read_text())

    def test_gcp_cleans_owned_resources(self):
        self.save_receipt("gcp")
        result = self.run_lab("gcp", "destroy", "matching")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"cleanup_ok lab={LAB}", result.stdout)
        calls = self.log.read_text()
        for resource in ("run services", "secrets", "iam service-accounts", "artifacts repositories"):
            self.assertIn(f"{resource} delete", calls)


if __name__ == "__main__":
    unittest.main()
