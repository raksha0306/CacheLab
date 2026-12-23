from pathlib import Path
import pytest
from dashboard.workloads import generate, parse


def test_examples():
    for path in Path("examples").glob("*.csv"):
        assert parse(path.read_text(), True)
    assert parse("address\n0x0\n04\n0\n8\n0", True) == parse("0,4 0,8,0")
    assert generate("Sequential",3,42) == [0,4,8]
    assert generate("Repeated",4,42,span=2) == [0,4,0,4]
    assert generate("Strided",3,42,16) == [0,16,32]
    assert generate("Random",99,42) == generate("Random",99,42)


@pytest.mark.parametrize("text", ["","address","1,2","-1","0x","18446744073709551616"])
def test_bad_csv(text):
    with pytest.raises(ValueError):
        parse(text, True)
