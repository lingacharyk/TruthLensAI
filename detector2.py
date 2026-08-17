import torch
import streamlit as st

from PIL import Image
from io import BytesIO

from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification
)


MODEL_NAME = "delpot/steganograph-ia-detector"


@st.cache_resource
def load_detector2():

    print("Loading TruthLens Detector 2...")

    processor = AutoImageProcessor.from_pretrained(
        MODEL_NAME,
        use_fast=False
    )

    model = AutoModelForImageClassification.from_pretrained(
        MODEL_NAME
    )

    model.eval()

    print("TruthLens Detector 2 loaded!")

    return processor, model


processor, model = load_detector2()


def detect_image_detector2(image_bytes):

    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    inputs = processor(
        images=image,
        return_tensors="pt"
    )

    with torch.no_grad():

        outputs = model(
            **inputs
        )

    probabilities = torch.softmax(
        outputs.logits,
        dim=-1
    )[0]

    real_probability = float(
        probabilities[0].item()
    )

    ai_probability = float(
        probabilities[1].item()
    )

    ai_percentage = ai_probability * 100
    real_percentage = real_probability * 100

    if ai_probability >= 0.90:

        result = "LIKELY AI-GENERATED"
        result_type = "ai"

    elif real_probability >= 0.90:

        result = "LIKELY AUTHENTIC"
        result_type = "authentic"

    else:

        result = "INCONCLUSIVE"
        result_type = "uncertain"

    return {
        "result": result,
        "result_type": result_type,
        "ai_probability": ai_probability,
        "real_probability": real_probability,
        "ai_percentage": ai_percentage,
        "real_percentage": real_percentage
    }