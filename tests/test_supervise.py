"""The supervisor replaces the server only for a settled generator edit that builds and changes the version."""

import galactic.supervise as supervise


def test_restarts_only_after_an_edit_that_builds(monkeypatch):
    started, stopped = [], []

    class FakeChild:
        def __init__(self, argv):
            self.number = len(started)
            started.append(self)

        def poll(self):
            return None

        def stop(self):
            stopped.append(self.number)

    monkeypatch.setattr(supervise, "POLL_S", 0)
    monkeypatch.setattr(supervise, "SETTLE_S", 0)
    monkeypatch.setattr(supervise, "MODEL_VERSION", "v1")
    # Polls: start, edit, settled (does not build), edit, settled (builds as v1), edit, settled (builds as v2).
    polls = iter(["s0", "s1", "s1", "s2", "s2", "s3", "s3"])
    def signature():
        try:
            return next(polls)
        except StopIteration:
            raise KeyboardInterrupt from None
    checks = iter([None, "v1", "v2"])
    monkeypatch.setattr(supervise, "signature", signature)
    monkeypatch.setattr(supervise, "check", lambda: next(checks))
    monkeypatch.setattr(supervise, "Child", FakeChild)

    supervise.run(["--port", "0"])

    assert len(started) == 2  # the first server, then one restart for v2
    assert stopped == [0, 1]  # the replaced server, then the last one on shutdown
