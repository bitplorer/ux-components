from tests.component_inputs import check_inputs
from ux_components.featuregrid import FeatureGrid


def test_inputs():
    check_inputs(FeatureGrid, items=lambda x: {"items": [(x, "")]})
    check_inputs(FeatureGrid, items=lambda x: {"items": [("", x)]})
