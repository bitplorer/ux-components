"""The gallery starts, and has a page for each component."""
import importlib


def test_each_component_has_a_page(gallery):
    shown = importlib.import_module("shown")
    assert 'id="orders"' in gallery.get("/").text
    for name, component in shown.SHOWN.items():
        assert f'id="{component.id}"' in gallery.get(f"/show/{name}").text, name
