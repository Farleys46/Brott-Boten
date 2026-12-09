import pytest

from backend.constants import MD_PATH
from ingestion import chunk_brottsbalken


@pytest.fixture(scope="module")
def chunks():
    return chunk_brottsbalken(MD_PATH)


def test_ids_unique(chunks):
    assert len({c.chunk_id for c in chunks}) == len(chunks)


def test_all_chapters(chunks):
    assert {c.kapitel_nr for c in chunks} == set(range(1, 39))


def test_no_leaked_headings(chunks):
    assert not any("###" in c.raw_text for c in chunks)


def test_no_overgangsbestammelser(chunks):
    assert not any("Denna lag träder i kraft" in c.raw_text for c in chunks)


def test_duplicates_are_inactive(chunks):
    assert all(c.status == "inaktiv" for c in chunks if "_v" in c.chunk_id)


def test_26_kap_has_active(chunks):
    assert any(c.status == "aktiv" for c in chunks if c.kapitel_nr == 26)
