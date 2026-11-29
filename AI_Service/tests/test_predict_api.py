import importlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import torch
from PIL import Image

from food_labels import CLASSES
from model_pipeline import build_food_classifier


class PredictionApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = tempfile.TemporaryDirectory()
        cls.addClassCleanup(work.cleanup)
        missing = Path(work.name) / "missing.pth"
        with patch.dict(os.environ, {"AI_MODEL_PATH": str(missing), "AI_ALLOW_IMAGENET_FALLBACK": "0"}):
            cls.service = importlib.import_module("app")
        cls.client = cls.service.app.test_client()

    def post(self, data, filename):
        return self.client.post("/predict", data={"image": (io.BytesIO(data), filename)})

    def test_missing_or_unreadable_upload_returns_json_400(self):
        broken = io.BytesIO()
        Image.new("RGB", (32, 24)).save(broken, "PNG")
        for response in [
            self.client.post("/predict"),
            self.post(b"", ""),
            self.post(b"a PDF or other unsupported file", "image.jpg"),
            self.post(broken.getvalue()[:24], "broken.png"),
        ]:
            self.assertEqual(response.status_code, 400)
            self.assertIs(response.json["success"], False)

    def test_large_upload_returns_json_413(self):
        response = self.post(b"x" * (6 * 1024 * 1024), "large.jpg")
        self.assertEqual(response.status_code, 413)
        self.assertIs(response.json["success"], False)

    def test_valid_image_is_unavailable_without_a_model(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 503)
        self.assertIsNone(response.json["model"])
        stream = io.BytesIO()
        Image.new("RGB", (24, 32)).save(stream, "PNG")
        self.assertEqual(self.post(stream.getvalue(), "image.png").status_code, 503)
