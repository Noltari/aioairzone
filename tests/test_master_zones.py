"""Test mode propagation from Airzone master zones."""

from unittest import IsolatedAsyncioTestCase

from aiohttp import ClientSession

from aioairzone.common import OperationMode
from aioairzone.localapi import AirzoneLocalApi, ConnectionOptions


class TestMasterZones(IsolatedAsyncioTestCase):
    """Exercise the local API parser without a network connection."""

    async def asyncSetUp(self) -> None:
        """Create a fresh API and a minimal zone response."""
        session = await self.enterAsyncContext(ClientSession())
        self.api = AirzoneLocalApi(session, ConnectionOptions("http://localhost"))
        self.zone = {
            "systemID": 1,
            "zoneID": 1,
            "on": 0,
            "mode": 2,
            "roomTemp": 21,
            "minTemp": 15,
            "maxTemp": 30,
            "units": 0,
        }

    def test_no_master_declared(self) -> None:
        """KNX zones without a master keep their own reported mode."""
        zones = [{**self.zone, "zoneID": i, "master_zoneID": None} for i in range(1, 7)]
        with self.assertNoLogs("aioairzone.localapi", level="WARNING"):
            for _ in range(2):
                self.api.parse_system_zones({"data": zones})
        for i in range(1, 7):
            self.assertEqual(
                self.api.get_zone(1, i).get_modes(),
                [OperationMode.COOLING, OperationMode.STOP],
            )

    def test_missing_explicit_master(self) -> None:
        """Keep reporting a referenced master that cannot be found."""
        with self.assertLogs("aioairzone.localapi", level="ERROR") as logs:
            self.api.parse_system_zones({"data": [{**self.zone, "master_zoneID": 2}]})
        self.assertIn("no master for 1:1", logs.output[0])

    def test_implicit_master(self) -> None:
        """A zone without a master ID still inherits an available master's modes."""
        master = {**self.zone, "zoneID": 2, "modes": [1, 2, 3]}
        self.api.parse_system_zones({"data": [self.zone, master]})
        self.assertIn(OperationMode.HEATING, self.api.get_zone(1, 1).get_modes())
