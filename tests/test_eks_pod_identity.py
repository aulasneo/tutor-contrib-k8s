"""EKS Pod Identity association rendering."""
import unittest

from test_otel_instrumentation import render_patch


class PodIdentityTests(unittest.TestCase):
    def associations(self, **settings):
        return [doc for doc in render_patch("k8s-deployments", **settings)
                if doc.get("kind") == "PodIdentityAssociation"]

    def test_disabled(self):
        self.assertEqual(self.associations(), [])

    def test_enabled(self):
        arn = "arn:aws:iam::123456789012:role/path/tutor"
        docs = self.associations(K8S_EKS_POD_IDENTITY_ROLE_ARN=arn,
                                 K8S_EKS_CLUSTER_NAME="cluster-1",
                                 K8S_NAMESPACE="site")
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0]["metadata"]["namespace"], "site")
        self.assertEqual(docs[0]["spec"], {"clusterName": "cluster-1", "namespace": "site",
                                           "serviceAccount": "default", "roleARN": arn})

    def test_invalid_configuration(self):
        for arn, cluster in [(None, "cluster"), (False, "cluster"),
                             ("arn:aws:iam::123456789012:role/team/", "cluster"),
                             ("arn:aws:iam::123456789012:user/name", "cluster"),
                             ("arn:aws:iam::123456789012:role/name", "")]:
            with self.subTest(arn=arn, cluster=cluster), self.assertRaises(ValueError):
                self.associations(K8S_EKS_POD_IDENTITY_ROLE_ARN=arn,
                                  K8S_EKS_CLUSTER_NAME=cluster)
