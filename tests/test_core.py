from moukey.core import auto_target
from moukey.discovery import Peer

NOTE = Peer("aaa", "NOTEBOOK", "192.168.0.20", 47474)
OTHER = Peer("bbb", "OUTRO", "192.168.0.30", 47474)


def test_reconnects_to_the_remembered_peer():
    assert auto_target("aaa", [OTHER, NOTE], busy=False, paused=False) == NOTE


def test_nothing_remembered_means_no_reconnect():
    assert auto_target(None, [NOTE], busy=False, paused=False) is None


def test_waits_until_the_peer_shows_up():
    assert auto_target("aaa", [OTHER], busy=False, paused=False) is None


def test_not_while_connected_or_after_disconnect_button():
    assert auto_target("aaa", [NOTE], busy=True, paused=False) is None
    assert auto_target("aaa", [NOTE], busy=False, paused=True) is None


def test_only_the_smaller_id_dials_on_its_own():
    # NOTE has id "aaa". a computer with a bigger id waits to be called
    assert auto_target("aaa", [NOTE], busy=False, paused=False, my_id="zzz") is None
    assert auto_target("aaa", [NOTE], busy=False, paused=False, my_id="000") == NOTE


def test_a_picture_bomb_is_not_opened(tmp_path):
    from PIL import Image

    from moukey.core import picture_ok, thumb

    big = tmp_path / "bomb.png"
    Image.new("1", (12000, 12000)).save(big)
    small = tmp_path / "ok.png"
    Image.new("RGB", (800, 600)).save(small)
    assert not picture_ok(big)
    assert thumb(big) == ""
    assert picture_ok(small)
    assert thumb(small).startswith("data:image/png")


def test_notices_when_the_other_side_hangs_up():
    import socket

    from moukey.core import hung_up

    a, b = socket.socketpair()
    try:
        assert not hung_up(a)
        b.sendall(b"yes")
        # data waiting is not hanging up, and checking doesn't eat it
        assert not hung_up(a)
        assert a.recv(3) == b"yes"
        b.close()
        assert hung_up(a)
    finally:
        a.close()


def test_question_closes_when_the_other_side_says_no():
    import socket

    from moukey import pairing
    from moukey.core import hung_up

    a, b = socket.socketpair()
    try:
        # the other person clicks cancel: "no" goes out, connection stays open a moment
        pairing.wire.send_frame(b, b"no")
        assert hung_up(a)
    finally:
        a.close()
        b.close()


def test_a_yes_waiting_doesnt_close_the_question():
    import socket

    from moukey import pairing
    from moukey.core import hung_up

    a, b = socket.socketpair()
    try:
        pairing.wire.send_frame(b, b"yes")
        assert not hung_up(a)
        # and it's still there to be read by the real answer
        assert pairing.wire.recv_frame(a) == b"yes"
    finally:
        a.close()
        b.close()
