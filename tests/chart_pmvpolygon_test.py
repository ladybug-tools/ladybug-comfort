
from ladybug_comfort.chart.polygonpmv import PolygonPMV
from ladybug_comfort.parameter.pmv import PMVParameter

from ladybug.epw import EPW
from ladybug.psychchart import PsychrometricChart
from ladybug.datacollection import HourlyContinuousCollection
from ladybug_geometry.geometry2d.line import LineSegment2D
from ladybug_geometry.geometry2d.polyline import Polyline2D


def test_polygonpmv_init():
    """Test the initialization of PolygonPMV and basic properties."""
    path = './tests/epw/chicago.epw'
    psych_chart = PsychrometricChart.from_epw(path)
    poly_obj = PolygonPMV(psych_chart, clo_value=[0.5, 1.0])

    str(poly_obj)  # test the sting representation

    assert poly_obj.psychrometric_chart is psych_chart
    assert poly_obj.rad_temperature == (None, None)
    assert poly_obj.air_speed == (0.1, 0.1)
    assert poly_obj.met_rate == (1.1, 1.1)
    assert poly_obj.clo_value == (0.5, 1.0)
    assert poly_obj.external_work == (0, 0)
    assert poly_obj.comfort_parameter.ppd_comfort_thresh == 10
    assert poly_obj.comfort_parameter.humid_ratio_upper == 1
    assert poly_obj.comfort_parameter.humid_ratio_lower == 0
    assert poly_obj.polygon_count == 2
    assert len(poly_obj.left_comfort_lines) == 2
    assert all(isinstance(pline, Polyline2D) for pline in poly_obj.left_comfort_lines)
    assert len(poly_obj.right_comfort_lines) == 2
    assert all(isinstance(pline, Polyline2D) for pline in poly_obj.right_comfort_lines)
    assert isinstance(poly_obj.left_comfort_line, Polyline2D)
    assert isinstance(poly_obj.right_comfort_line, Polyline2D)
    assert len(poly_obj.comfort_polygons) == 2
    assert len(poly_obj.merged_comfort_polygon) == 4
    assert isinstance(poly_obj.merged_comfort_polygon[0], Polyline2D)
    assert isinstance(poly_obj.merged_comfort_polygon[1], LineSegment2D)
    assert isinstance(poly_obj.merged_comfort_polygon[2], Polyline2D)
    assert isinstance(poly_obj.merged_comfort_polygon[3], Polyline2D)
    assert len(poly_obj.comfort_values) == 2
    assert all(isinstance(dat, HourlyContinuousCollection)
               for dat in poly_obj.comfort_data)
    assert len(poly_obj.merged_comfort_values) == 8760
    assert isinstance(poly_obj.merged_comfort_data, HourlyContinuousCollection)
    assert not poly_obj.is_comfort_too_hot
    assert not poly_obj.is_comfort_too_cold


def test_evaporative_cooling_polygon():
    """Test the evaporative_cooling_polygon method."""
    # test the polygon with the default comfort settings
    psych_chart = PsychrometricChart(20, 50)
    poly_obj = PolygonPMV(psych_chart)
    evap_poly = poly_obj.evaporative_cooling_polygon()
    val_list = poly_obj.evaluate_polygon(evap_poly)
    assert val_list == [0]

    # test the polygon with custom comfort settings
    psych_chart = PsychrometricChart(35, 10)
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_obj = PolygonPMV(psych_chart, comfort_parameter=pmv_par)
    evap_poly = poly_obj.evaporative_cooling_polygon()
    val_list = poly_obj.evaluate_polygon(evap_poly)
    assert val_list == [1]


def test_fan_use_polygon():
    """Test the fan_use_polygon method."""
    # test the polygon with the default comfort settings
    psych_chart = PsychrometricChart(20, 50)
    poly_obj = PolygonPMV(psych_chart)
    fan_poly = poly_obj.fan_use_polygon()
    val_list = poly_obj.evaluate_polygon(fan_poly)
    assert val_list == [0]

    # test the polygon with custom comfort settings
    psych_chart = PsychrometricChart(30, 30)
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_obj = PolygonPMV(psych_chart, comfort_parameter=pmv_par)
    fan_poly = poly_obj.fan_use_polygon(1.5)
    val_list = poly_obj.evaluate_polygon(fan_poly)
    assert val_list == [1]


def test_night_flush_polygon():
    """Test the night_flush_polygon method."""
    # test the polygon with the default comfort settings
    path = './tests/epw/chicago.epw'
    epw = EPW(path)
    psych_chart = PsychrometricChart(epw.dry_bulb_temperature, epw.relative_humidity)
    poly_obj = PolygonPMV(psych_chart)
    nf_poly = poly_obj.night_flush_polygon()
    val_list = poly_obj.evaluate_night_flush_polygon(nf_poly, epw.dry_bulb_temperature)
    assert 0 < sum(val_list) < 8760

    # test the polygon with custom comfort settings
    psych_chart = PsychrometricChart(30, 30, max_temperature=40)
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_obj = PolygonPMV(psych_chart, comfort_parameter=pmv_par)
    nf_poly = poly_obj.night_flush_polygon(16)
    val_list = poly_obj.evaluate_night_flush_polygon(nf_poly, [20])
    assert val_list == [1]


def test_internal_heat_polygon():
    """Test the internal_heat_polygon method."""
    # test the polygon with the default comfort settings
    psych_chart = PsychrometricChart(25, 50)
    poly_obj = PolygonPMV(psych_chart)
    inht_poly = poly_obj.internal_heat_polygon()
    val_list = poly_obj.evaluate_polygon(inht_poly)
    assert val_list == [0]

    # test the polygon with custom comfort settings
    psych_chart = PsychrometricChart(15, 50)
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_obj = PolygonPMV(psych_chart, comfort_parameter=pmv_par)
    inht_poly = poly_obj.internal_heat_polygon()
    val_list = poly_obj.evaluate_polygon(inht_poly)
    assert val_list == [1]


def test_passive_solar_polygon():
    """Test the passive_solar_polygon method."""
    # test the polygon with the default comfort settings
    path = './tests/epw/chicago.epw'
    epw = EPW(path)
    psych_chart = PsychrometricChart(epw.dry_bulb_temperature, epw.relative_humidity)
    poly_obj = PolygonPMV(psych_chart)
    sol_vals, delta = poly_obj.evaluate_passive_solar(epw.global_horizontal_radiation)
    sol_poly = poly_obj.passive_solar_polygon(delta)
    sol_poly = poly_obj.passive_solar_polygon(delta)
    assert len(sol_poly) == 4
    assert 0 < sum(sol_vals) < 8760

    # test the polygon with custom comfort settings
    psych_chart = PsychrometricChart(15, 30, max_temperature=40)
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_obj = PolygonPMV(psych_chart, comfort_parameter=pmv_par)
    sol_vals, delta = poly_obj.evaluate_passive_solar([200])
    sol_poly = poly_obj.passive_solar_polygon(delta)
    assert sol_vals == [1]

    # test the polygon with custom comfort settings
    psych_chart = PsychrometricChart(10, 30, max_temperature=40)
    pmv_par = PMVParameter(humid_ratio_upper=0.014, humid_ratio_lower=0.005)
    poly_obj = PolygonPMV(psych_chart, comfort_parameter=pmv_par)
    bal = 12.8
    sol_vals, delta = poly_obj.evaluate_passive_solar([200], balance_temperature=bal)
    sol_poly = poly_obj.passive_solar_polygon(delta, bal)
    assert sol_vals == [1]


def test_shade_line():
    """Test the shade_line method."""
    # test with default balance_temperature=None
    psych_chart = PsychrometricChart(20, 50)
    poly_obj = PolygonPMV(psych_chart)
    shd_line = poly_obj.shade_line()
    assert isinstance(shd_line, Polyline2D)
    assert shd_line == poly_obj.internal_heat_polygon()[2]

    # test with numeric balance_temperature
    shd_bal = poly_obj.shade_line(12.8)
    assert isinstance(shd_bal, LineSegment2D)
    assert shd_bal == poly_obj.internal_heat_polygon(12.8)[0]

    # test with custom comfort settings and IP chart
    psych_chart_ip = PsychrometricChart(20, 50, min_temperature=0, max_temperature=120,
                                        use_ip=True)
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_ip = PolygonPMV(psych_chart_ip, comfort_parameter=pmv_par)
    shd_ip_none = poly_ip.shade_line()
    assert isinstance(shd_ip_none, Polyline2D)
    assert shd_ip_none == poly_ip.internal_heat_polygon()[2]
    shd_ip_bal = poly_ip.shade_line(12.8)
    assert isinstance(shd_ip_bal, LineSegment2D)
    assert shd_ip_bal == poly_ip.internal_heat_polygon(12.8)[0]

    # test off-chart / invalid balance temperature returning None
    assert poly_obj.shade_line(30) is None
    hot_chart = PsychrometricChart(25, 50, min_temperature=10)
    hot_poly = PolygonPMV(hot_chart)
    assert hot_poly.shade_line(8) is None
    cold_chart = PsychrometricChart(26, 50, min_temperature=25, max_temperature=50)
    cold_poly = PolygonPMV(cold_chart)
    assert cold_poly.shade_line() is None
    assert cold_poly.shade_line(12.8) is None


def test_active_heating_polygon():
    """Test the active_heating_polygon method."""
    # test with default comfort settings and balance_temperature=None
    psych_chart = PsychrometricChart(10, 50)
    poly_obj = PolygonPMV(psych_chart)
    heat_poly = poly_obj.active_heating_polygon()
    assert isinstance(heat_poly, tuple)
    assert poly_obj.evaluate_polygon(heat_poly) == [1]

    # test comfort and hot points are outside active heating
    assert PolygonPMV(PsychrometricChart(24, 50)).evaluate_polygon(heat_poly) == [0]
    assert PolygonPMV(PsychrometricChart(30, 50)).evaluate_polygon(heat_poly) == [0]

    # test with numeric balance_temperature
    heat_bal = poly_obj.active_heating_polygon(12.8)
    assert isinstance(heat_bal, tuple)
    assert poly_obj.evaluate_polygon(heat_bal) == [1]
    poly_15 = PolygonPMV(PsychrometricChart(15, 50))
    assert poly_15.evaluate_polygon(poly_15.active_heating_polygon(12.8)) == [0]
    assert poly_15.evaluate_polygon(poly_15.active_heating_polygon()) == [1]

    # test with custom comfort settings (both humid_ratio_upper and lower)
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_hr = PolygonPMV(PsychrometricChart(10, 75), comfort_parameter=pmv_par)
    heat_hr_none = poly_hr.active_heating_polygon()
    heat_hr_bal = poly_hr.active_heating_polygon(12.8)
    assert poly_hr.evaluate_polygon(heat_hr_none) == [1]
    assert poly_hr.evaluate_polygon(heat_hr_bal) == [1]
    # point above humid_ratio_upper or below humid_ratio_lower should be 0
    assert PolygonPMV(
        PsychrometricChart(15, 95), comfort_parameter=pmv_par
    ).evaluate_polygon(heat_hr_none) == [0]
    assert PolygonPMV(
        PsychrometricChart(10, 10), comfort_parameter=pmv_par
    ).evaluate_polygon(heat_hr_none) == [0]

    # test with high min_temperature where humid_ratio_upper hits left border
    poly_min15 = PolygonPMV(
        PsychrometricChart(16, 60, min_temperature=15, max_temperature=50),
        comfort_parameter=pmv_par)
    heat_min15 = poly_min15.active_heating_polygon()
    assert poly_min15.evaluate_polygon(heat_min15) == [1]

    # test IP chart
    psych_chart_ip = PsychrometricChart(10, 75, min_temperature=0, max_temperature=120,
                                        use_ip=True)
    poly_ip = PolygonPMV(psych_chart_ip, comfort_parameter=pmv_par)
    assert poly_ip.evaluate_polygon(poly_ip.active_heating_polygon()) == [1]
    assert poly_ip.evaluate_polygon(poly_ip.active_heating_polygon(12.8)) == [1]

    # test edge cases returning None
    assert poly_min15.active_heating_polygon(12.8) is None
    cold_poly = PolygonPMV(
        PsychrometricChart(26, 50, min_temperature=25, max_temperature=50))
    assert cold_poly.active_heating_polygon() is None


def test_active_cooling_polygon():
    """Test the active_cooling_polygon method."""
    # test with default comfort settings (humid_ratio_upper=1)
    poly_hot = PolygonPMV(PsychrometricChart(30, 50))
    cool_poly = poly_hot.active_cooling_polygon()
    assert isinstance(cool_poly, tuple)
    assert poly_hot.evaluate_polygon(cool_poly) == [1]
    assert PolygonPMV(PsychrometricChart(25, 90)).evaluate_polygon(cool_poly) == [1]
    assert PolygonPMV(PsychrometricChart(22, 50)).evaluate_polygon(cool_poly) == [0]
    assert PolygonPMV(PsychrometricChart(10, 50)).evaluate_polygon(cool_poly) == [0]

    # test when humid_ratio_upper is not 1 but does NOT affect comfort polygon
    pmv_high_hr = PMVParameter(humid_ratio_upper=0.025)
    poly_high_hr = PolygonPMV(PsychrometricChart(25, 90), comfort_parameter=pmv_high_hr)
    cool_high_hr = poly_high_hr.active_cooling_polygon()
    assert poly_high_hr.evaluate_polygon(cool_high_hr) == [1]
    assert PolygonPMV(
        PsychrometricChart(15, 90), comfort_parameter=pmv_high_hr
    ).evaluate_polygon(cool_high_hr) == [0]

    # test when humid_ratio_upper affects entire top of comfort polygon
    pmv_cut_all = PMVParameter(humid_ratio_upper=0.012, humid_ratio_lower=0.005)
    poly_cut_all = PolygonPMV(PsychrometricChart(19, 95), comfort_parameter=pmv_cut_all)
    cool_cut_all = poly_cut_all.active_cooling_polygon()
    assert poly_cut_all.evaluate_polygon(cool_cut_all) == [1]
    # point inside comfort below 0.012 should be 0; dry hot point below 0.005 should be 0
    assert PolygonPMV(
        PsychrometricChart(21, 50), comfort_parameter=pmv_cut_all
    ).evaluate_polygon(cool_cut_all) == [0]
    assert PolygonPMV(
        PsychrometricChart(30, 5), comfort_parameter=pmv_cut_all
    ).evaluate_polygon(cool_cut_all) == [0]
    assert PolygonPMV(
        PsychrometricChart(30, 40), comfort_parameter=pmv_cut_all
    ).evaluate_polygon(cool_cut_all) == [1]

    # test when humid_ratio_upper partially affects comfort polygon (len == 5)
    pmv_cut_part = PMVParameter(humid_ratio_upper=0.017)
    poly_cut_part = PolygonPMV(
        PsychrometricChart(23, 98), comfort_parameter=pmv_cut_part)
    assert len(poly_cut_part.merged_comfort_polygon) == 5
    cool_cut_part = poly_cut_part.active_cooling_polygon()
    assert poly_cut_part.evaluate_polygon(cool_cut_part) == [1]
    assert PolygonPMV(
        PsychrometricChart(21, 98), comfort_parameter=pmv_cut_part
    ).evaluate_polygon(cool_cut_part) == [0]
    assert PolygonPMV(
        PsychrometricChart(18, 95), comfort_parameter=pmv_cut_part
    ).evaluate_polygon(cool_cut_part) == [0]

    # test when chart max_temperature has saturation below max_humidity_ratio
    poly_low_max = PolygonPMV(
        PsychrometricChart(24, 90, max_temperature=28, max_humidity_ratio=0.03),
        comfort_parameter=pmv_cut_all)
    assert poly_low_max.evaluate_polygon(poly_low_max.active_cooling_polygon()) == [1]

    # test when min_temperature is high enough that humid_ratio_upper hits left border
    pmv_low_hr = PMVParameter(humid_ratio_upper=0.008)
    poly_left_border = PolygonPMV(
        PsychrometricChart(16, 90, min_temperature=15, max_temperature=50),
        comfort_parameter=pmv_low_hr)
    assert poly_left_border.evaluate_polygon(
        poly_left_border.active_cooling_polygon()) == [1]

    # test IP chart
    psych_chart_ip = PsychrometricChart(19, 95, min_temperature=0, max_temperature=120,
                                        use_ip=True)
    poly_ip = PolygonPMV(psych_chart_ip, comfort_parameter=pmv_cut_all)
    assert poly_ip.evaluate_polygon(poly_ip.active_cooling_polygon()) == [1]

    # test off-chart hot side returning None
    too_hot_poly = PolygonPMV(
        PsychrometricChart(10, 50, min_temperature=-20, max_temperature=20))
    assert too_hot_poly.active_cooling_polygon() is None


def test_epw_heating_cooling_partition():
    """Test that active heating, comfort, and cooling partition EPW chart hours."""
    epw = EPW('./tests/epw/chicago.epw')
    psych_chart = PsychrometricChart(epw.dry_bulb_temperature, epw.relative_humidity)

    # default comfort parameters
    poly_obj = PolygonPMV(psych_chart)
    heat_vals = poly_obj.evaluate_polygon(poly_obj.active_heating_polygon())
    comf_vals = poly_obj.merged_comfort_values
    cool_vals = poly_obj.evaluate_polygon(poly_obj.active_cooling_polygon())
    for t, rh, h, c, cl in zip(
            epw.dry_bulb_temperature, epw.relative_humidity,
            heat_vals, comf_vals, cool_vals):
        if -20 < t < 50:
            assert h + c + cl == 1, (t, rh, h, c, cl)

    # with balance temperature and internal heat
    bal = 12.8
    heat_bal_vals = poly_obj.evaluate_polygon(poly_obj.active_heating_polygon(bal))
    inht_vals = poly_obj.evaluate_polygon(poly_obj.internal_heat_polygon(bal))
    for t, rh, hb, ih, c, cl in zip(
            epw.dry_bulb_temperature, epw.relative_humidity,
            heat_bal_vals, inht_vals, comf_vals, cool_vals):
        if -20 < t < 50:
            assert hb + ih + c + cl == 1, (t, rh, hb, ih, c, cl)

    # with humid_ratio_upper affecting the comfort polygon
    pmv_par = PMVParameter(humid_ratio_upper=0.012)
    poly_hr = PolygonPMV(psych_chart, comfort_parameter=pmv_par)
    heat_hr = poly_hr.evaluate_polygon(poly_hr.active_heating_polygon())
    comf_hr = poly_hr.merged_comfort_values
    cool_hr = poly_hr.evaluate_polygon(poly_hr.active_cooling_polygon())
    for t, rh, h, c, cl in zip(
            epw.dry_bulb_temperature, epw.relative_humidity,
            heat_hr, comf_hr, cool_hr):
        if -20 < t < 50:
            assert h + c + cl == 1, (t, rh, h, c, cl)


def test_evaluate_shade():
    """Test the evaluate_shade method."""
    # single-point checks with Polyline2D (balance_temperature=None)
    poly_hot = PolygonPMV(PsychrometricChart(30, 50))
    shd_poly = poly_hot.shade_line()
    assert poly_hot.evaluate_shade(shd_poly, [200], [1]) == [1]
    assert poly_hot.evaluate_shade(shd_poly, [0], [1]) == [0]
    assert poly_hot.evaluate_shade(shd_poly, [200], [0]) == [0]
    poly_cold = PolygonPMV(PsychrometricChart(10, 50))
    assert poly_cold.evaluate_shade(poly_cold.shade_line(), [200], [1]) == [0]

    # inside comfort: small irradiance does not push past comfort right edge
    poly_comf = PolygonPMV(PsychrometricChart(24, 50))
    shd_comf = poly_comf.shade_line()
    assert poly_comf.evaluate_shade(shd_comf, [10], [1]) == [0]
    assert poly_comf.evaluate_shade(shd_comf, [200], [1]) == [1]
    assert poly_comf.evaluate_shade(
        shd_comf, [10], [1], solar_heat_capacity=5) == [1]
    assert poly_comf.evaluate_shade(
        shd_comf, [10], [1], time_constant=20, solar_heat_capacity=20) == [1]

    # single-point checks with LineSegment2D and balance_temperature=12.8
    poly_mid = PolygonPMV(PsychrometricChart(15, 50))
    shd_seg = poly_mid.shade_line(12.8)
    assert poly_mid.evaluate_shade(
        shd_seg, [10], [1], balance_temperature=12.8) == [0]
    assert poly_mid.evaluate_shade(
        shd_seg, [50], [1], balance_temperature=12.8) == [1]
    assert poly_cold.evaluate_shade(
        poly_cold.shade_line(12.8), [200], [1], balance_temperature=12.8) == [0]

    # IP chart check
    poly_ip = PolygonPMV(PsychrometricChart(
        24, 50, min_temperature=0, max_temperature=120, use_ip=True))
    assert poly_ip.evaluate_shade(poly_ip.shade_line(), [10], [1]) == [0]
    assert poly_ip.evaluate_shade(poly_ip.shade_line(), [200], [1]) == [1]

    # single-point check above humid_ratio_upper: left of shade_line should be 0
    pmv_par = PMVParameter(humid_ratio_upper=0.008, humid_ratio_lower=0.005)
    poly_above_left = PolygonPMV(
        PsychrometricChart(15, 90), comfort_parameter=pmv_par)
    assert poly_above_left.evaluate_shade(
        poly_above_left.shade_line(), [200], [1]) == [0]
    poly_above_right = PolygonPMV(
        PsychrometricChart(25, 60), comfort_parameter=pmv_par)
    assert poly_above_right.evaluate_shade(
        poly_above_right.shade_line(), [200], [1]) == [1]

    # annual EPW checks with both Polyline2D and LineSegment2D
    epw = EPW('./tests/epw/chicago.epw')
    psych_chart = PsychrometricChart(epw.dry_bulb_temperature, epw.relative_humidity)
    poly_obj = PolygonPMV(psych_chart)
    cool_vals = poly_obj.evaluate_polygon(poly_obj.active_cooling_polygon())
    comf_vals = poly_obj.merged_comfort_values
    inht_vals = poly_obj.evaluate_polygon(poly_obj.internal_heat_polygon(12.8))
    comb_vals = [1 if (c == 1 or cl == 1 or ih == 1) else 0
                 for c, cl, ih in zip(comf_vals, cool_vals, inht_vals)]
    comb_coll = poly_obj.create_collection(comb_vals, 'Combined')

    shd_none_vals = poly_obj.evaluate_shade(
        poly_obj.shade_line(), epw.global_horizontal_radiation, comb_coll)
    shd_bal_vals = poly_obj.evaluate_shade(
        poly_obj.shade_line(12.8), epw.global_horizontal_radiation, comb_coll,
        balance_temperature=12.8)
    shd_high_cap = poly_obj.evaluate_shade(
        poly_obj.shade_line(), epw.global_horizontal_radiation, comb_coll,
        solar_heat_capacity=500)
    assert 0 < sum(shd_high_cap) < sum(shd_none_vals) < sum(shd_bal_vals) < 8760
    for comb, sn, sb in zip(comb_vals, shd_none_vals, shd_bal_vals):
        if comb == 0:
            assert sn == 0 and sb == 0
        if sn == 1:
            assert sb == 1

    # test subset AnalysisPeriod chart with annual irradiance
    from ladybug.analysisperiod import AnalysisPeriod
    july = AnalysisPeriod(7, 1, 0, 7, 31, 23)
    july_db = epw.dry_bulb_temperature.filter_by_analysis_period(july)
    july_rh = epw.relative_humidity.filter_by_analysis_period(july)
    july_chart = PsychrometricChart(july_db, july_rh)
    july_poly = PolygonPMV(july_chart)
    july_comf = july_poly.merged_comfort_data
    july_shd = july_poly.evaluate_shade(
        july_poly.shade_line(12.8), epw.global_horizontal_radiation, july_comf,
        balance_temperature=12.8)
    assert len(july_shd) == len(july_db)
    assert 0 < sum(july_shd) < len(july_db)
