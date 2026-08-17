import numpy as np
import streamlit as st
from PIL import Image
from io import BytesIO

from transformers import AutoImageProcessor
from optimum.onnxruntime import ORTModelForImageClassification


MODEL_NAME = "onnx-community/ai-image-detect-distilled-ONNX"


@st.cache_resource
def load_detector():

    print("Loading TruthLens Detector 1...")

    processor = AutoImageProcessor.from_pretrained(
        MODEL_NAME,
        use_fast=False
    )

    model = ORTModelForImageClassification.from_pretrained(
        MODEL_NAME,
        subfolder="onnx"
    )

    print("TruthLens Detector 1 loaded!")

    return processor, model


processor, model = load_detector()


def softmax(values):

    values = np.asarray(values)

    exp_values = np.exp(
        values - np.max(values)
    )

    return exp_values / exp_values.sum()


def detect_image(image_bytes):

    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    inputs = processor(
        images=image,
        return_tensors="np"
    )

    outputs = model(
        **inputs
    )

    probabilities = softmax(
        outputs.logits[0]
    )

    fake_probability = float(
        probabilities[0]
    )

    real_probability = float(
        probabilities[1]
    )

    fake_percentage = fake_probability * 100
    real_percentage = real_probability * 100

    if fake_probability >= 0.75:

        result = "LIKELY AI-GENERATED"
        result_type = "ai"

    elif real_probability >= 0.75:

        result = "LIKELY AUTHENTIC"
        result_type = "authentic"

    else:

        result = "INCONCLUSIVE"
        result_type = "uncertain"

    return {
        "result": result,
        "result_type": result_type,
        "fake_probability": fake_probability,
        "real_probability": real_probability,
        "fake_percentage": fake_percentage,
        "real_percentage": real_percentage
    }