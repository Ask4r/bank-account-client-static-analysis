import os
import time
import pytest
from subprocess import Popen, PIPE, STDOUT, TimeoutExpired  # nosec B404
from pathlib import Path
from uuid import uuid4
from shutil import which

from ru.hse.client.Client import Client


def _wait_for_server(process: Popen, log_path: Path, timeout_s: float) -> None:
    ready_message = "Server is running on http://localhost:7000"
    deadline = time.monotonic() + timeout_s
    while True:
        output = log_path.read_text(encoding="utf-8", errors="replace")
        status = process.poll()
        if status is not None:
            raise RuntimeError(
                f"Java server exited with code {status} during startup\n{output}"
            )
        if ready_message in output.splitlines():
            return
        if time.monotonic() >= deadline:
            raise TimeoutError(
                f"Java server was not ready within {timeout_s}s\n{output}"
            )
        time.sleep(0.05)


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
        server_workdir = tmp_path_factory.mktemp("server")
        log_path = server_workdir / "server.log"
        with log_path.open("wb") as log:
            with Popen(  # nosec B603
                [java, "-jar", str(jar_path)],
                cwd=server_workdir,
                stdout=log,
                stderr=STDOUT,
                stdin=PIPE,
                text=True,
            ) as process:
                try:
                    _wait_for_server(process, log_path, timeout_s=12)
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
