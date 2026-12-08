import pytest

from frontend.formatting import formatera_kalla


@pytest.mark.parametrize(
    ("chunk_id", "forvantat"),
    [
        ("3_kap_1_§", "3 kap. 1 §"),
        ("4_kap_4_a_§", "4 kap. 4 a §"),
        ("27_kap_2_§_v2", "27 kap. 2 §"),
        ("okant-format", "okant-format"),
    ],
)
def test_formatera_kalla(chunk_id, forvantat):
    assert formatera_kalla(chunk_id) == forvantat
