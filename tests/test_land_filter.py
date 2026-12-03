from land_filter import is_kirovohrad, kiro_status
import build_barometer as bb


def test_rivne_with_oleksandriiska_rejected():
    # кейс власника 03.12.2026: «Олександрійська», а насправді Рівненщина
    t = "Продаж паю 2,1 га. Олександрійська сільська громада, Рівненський район, Рівненська область. Ціна 180 000 грн"
    assert not is_kirovohrad(t)
    assert not is_kirovohrad("Ділянка 3,5 га біля м. Рівне, с. Олександрія, Олександрійська громада")


def test_bare_oleksandriia_not_enough():
    assert not is_kirovohrad("Продаж ділянки 2 га, Олександрійська громада, ціна 150 000 грн")


def test_cadastral_decides():
    assert is_kirovohrad("Пай 4 га, кадастровий 3520386600:02:000:0184")
    ok, why = kiro_status("Пай 4 га, Олександрійська, кадастр 5624681500:01:000:0123")
    assert not ok and "56" in why


def test_kirovohrad_explicit_and_district():
    assert is_kirovohrad("Продаж 5,2 га, Кіровоградська обл., Олександрійський р-н, рівне поле")
    assert is_kirovohrad("Оренда 10 га, Олександрійський район, с. Миколаївка, суми оплати щороку")
    assert is_kirovohrad("Кропивницький район, 3 га, ціна 120 000 грн")


def test_codes_in_prices_and_phones_ignored():
    assert not is_kirovohrad("Продаж 2 га за 352 100 грн, тел. 0673521234")


def test_mixed_region_digest_rejected():
    assert not is_kirovohrad("Лоти тижня: Кіровоградська обл. 2 га; Черкаська обл. 5 га")


def test_prepare_land_drops_foreign_records():
    land = {"records": [
        {"type": "продаж", "district": "", "price_per_ha": 300000, "raw": "Олександрійська громада, Рівненська область, 2 га"},
        {"type": "продаж", "district": "Олександрійський", "price_per_ha": 90000, "raw": "Кіровоградська обл., Олександрійський р-н, 2 га"},
    ]}
    out = bb.prepare_land(land)
    assert out["stats"]["total_lots"] == 1 and out["stats"]["avg_price_ha"] == 90000
