from ipaddress import ip_address
from pathlib import Path
import socket
import subprocess  # nosec B404
import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url):
        self.connection_uri = url

    def _post(self, path, data):
        try:
            response = requests.post(
                f"{self.connection_uri}/{path}", json=data, timeout=10
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as exc:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(exc))
        except requests.RequestException as exc:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(exc))

    def ping(self, host: str, retry_count: int) -> bool:
        try:
            address = str(ip_address(socket.gethostbyname(host)))
            ping_path = "/sbin/ping" if Path("/sbin/ping").exists() else "/bin/ping"
            for _ in range(max(1, retry_count)):
                result = subprocess.run(  # nosec B603
                    [ping_path, "-c", "1", address], timeout=5, check=False
                )
                if result.returncode == 0:
                    return True
        except (OSError, subprocess.TimeoutExpired):
            return False
        return False

    def withdraw(self, login, session, balance):
        return self._post(
            "account/withdraw", {"login": login, "session": session, "amount": balance}
        )

    def deposit(self, login, session, amount):
        return self._post(
            "account/deposit", {"login": login, "session": session, "amount": amount}
        )

    def get_balance(self, login, session):
        return self._post("account/balance", {"login": login, "session": session})

    def register(self, login, password):
        return self._post("register", {"login": login, "password": password})

    def login(self, login, password):
        return self._post("login", {"login": login, "password": password})

    def logout(self, login, active_session):
        return self._post("account/logout", {"login": login, "session": active_session})
