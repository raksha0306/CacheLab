import random
import pytest
from dashboard.simulator import simulate, analyze

TRACE = [0,4,0,8,0]


@pytest.mark.parametrize("ways,hits,evictions,amat", [(1,1,2,81),(2,2,1,61)])
def test_reference(ways,hits,evictions,amat):
    r = simulate(TRACE,8,4,ways,"LRU")
    assert (r["hits"], r["misses"], r["evictions"]) == (hits,5-hits,evictions)
    assert (r["hit_rate"],r["miss_rate"],r["amat"]) == (hits/5,(5-hits)/5,amat)
    assert r["events"][3][-1] == str(ways-1)


def test_blocks_and_hex():
    r = simulate(["0x0",3,4,7,"0XFFFFFFFFFFFFFFFF",2**64-1],8,4,1,"LRU")
    assert [e[4] for e in r["events"]] == ["Miss","Hit"]*3
    assert r["events"][-1][0] == "0xffffffffffffffff"


def test_policies():
    r, p, layouts = analyze(TRACE,8,4,2,"LRU",42,2,50,2)
    assert p["FIFO"]["hits"] == 1 and p["LRU"]["hits"] == 2
    assert layouts["Direct"]["hits"] == 1 and r["amat"] == 32
    trace = list(range(100))
    def run(seed):
        return simulate(trace,4,1,4,"Random",seed)
    assert run(3) == run(3) != run(4)
    assert run(3)["evictions"] == 96


@pytest.mark.parametrize("policy", ["FIFO","LRU"])
@pytest.mark.parametrize("ways", [1,2,4,8])
def test_against_ordered_lists(policy, ways):
    rng = random.Random(74)
    trace = [rng.randrange(96) for _ in range(500)]
    rows = [[] for _ in range(8//ways)]
    events = simulate(trace,32,4,ways,policy)["events"]
    for addr, event in zip(trace,events,strict=True):
        block = addr//4
        row = rows[block % len(rows)]
        assert (event[4]=="Hit") == (block in row)
        if block in row:
            if policy == "LRU":
                row.remove(block)
                row.append(block)
        else:
            if len(row) == ways:
                assert int(event[5]) == row.pop(0)//len(rows)
            row.append(block)


@pytest.mark.parametrize("args", [
    ([],8,4,1,"FIFO"), ([-1],8,4,1,"FIFO"), ([2**64],8,4,1,"FIFO"),
    (["0xz"],8,4,1,"FIFO"), ([0],0,4,1,"LRU"), ([0],8,0,1,"LRU"),
    ([0],8,4,0,"FIFO"), ([0],8,4,3,"FIFO"), ([0],8,4,1,"BAD"),
    ([0],12,4,1,"LRU"), ([0],8,4,1,"LRU",42,-1), ([0]*100001,8,4,1,"LRU")])
def test_rejection(args):
    with pytest.raises(ValueError):
        simulate(*args)


def test_detail_bound():
    r = simulate(range(100000),16,4,2,"FIFO")
    assert len(r["events"]) == 1000
    assert r["hits"] == 75000 and max(row[-1] for row in r["lines"]) == 100000
