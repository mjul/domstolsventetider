import domstolsventetider.hovedforhandling as sut


def test_simulate_can_run_a_single_iteration():
    m = sut.HovedforhandlingScheduler(backlog_n=0, b1=0.5, b2=0.5, b3=0.5)
    m.simulate(antal_sager=1, seed=1)
    assert m.p_ledig == 0.125