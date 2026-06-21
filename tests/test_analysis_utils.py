import pytest

matplotlib = pytest.importorskip('matplotlib')
from analytics.metrics import generate_heatmap_image
from PIL import Image as PILImage


def test_generate_heatmap_image_empty():
    img = generate_heatmap_image([])
    assert img.size == (400, 300)
    white_img = PILImage.new('RGB', img.size, 'white')
    assert list(img.getdata()) == list(white_img.getdata())


def test_generate_heatmap_image_basic():
    interactions = [{'from': 'A', 'to': 'B', 'weight': 1}]
    img = generate_heatmap_image(interactions)
    assert img.size[0] > 0 and img.size[1] > 0
    assert any(pixel != (255, 255, 255) for pixel in img.convert('RGB').getdata())
