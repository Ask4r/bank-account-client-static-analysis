import os
import time
import socket
import pytest
from subprocess import Popen, PIPE, TimeoutExpired  # nosec B404
from pathlib import Path
from uuid import uuid4
from shutil import which

from ru.hse.client.Client import Client


def _wait_port(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.3):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"Server did not start on {host}:{port} within {timeout_s}s")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self, tmp_path_factory):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        java = which("java")
        if java is None:
            pytest.fail("System tests require Java on PATH")
        with Popen(  # nosec B603
            [java, "-jar", str(jar_path)],
            cwd=tmp_path_factory.mktemp("server"),
            stdin=PIPE,
            text=True,
        ) as process:
            try:
                _wait_port("127.0.0.1", 7000, timeout_s=12)
                yield "local-server"
            finally:
                try:
                    process.communicate("stop\n", timeout=5)
                except TimeoutExpired:
                    process.kill()
                    process.wait()

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        # arrange
        rand_value = uuid4().hex
        login = f"register_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert isinstance(account.active_session, int)

        assert self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        rand_value = uuid4().hex
        login = f"relogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        assert self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert isinstance(account.active_session, int)

        assert self.client.logout(account)
