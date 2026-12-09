from kinolabs.units import Q_, Traced


def test_traced_keeps_source_through_conversion():
    duty = Traced(Q_(3.6, "MJ/s"), source="eq. E-1 reboiler duty")
    converted = duty.to("MW")
    assert abs(converted.value.magnitude - 3.6) < 1e-12
    assert converted.source == "eq. E-1 reboiler duty"
