import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from subnet_calculator import contains, describe, main, parse_network, smallest_prefix_for_hosts


class DescribeTests(unittest.TestCase):
    def test_slash24_from_host_address(self):
        info = describe(parse_network("192.168.1.10/24"))
        self.assertEqual(info["network"], "192.168.1.0/24")
        self.assertEqual(info["netmask"], "255.255.255.0")
        self.assertEqual(info["wildcard_mask"], "0.0.0.255")
        self.assertEqual(info["broadcast_address"], "192.168.1.255")
        self.assertEqual(info["first_usable"], "192.168.1.1")
        self.assertEqual(info["last_usable"], "192.168.1.254")
        self.assertEqual(info["usable_hosts"], 254)
        self.assertTrue(info["is_private"])

    def test_netmask_form(self):
        info = describe(parse_network("10.0.5.9 255.255.255.192"))
        self.assertEqual(info["network"], "10.0.5.0/26")
        self.assertEqual(info["usable_hosts"], 62)
        self.assertEqual(info["last_usable"], "10.0.5.62")

    def test_slash31_point_to_point(self):
        info = describe(parse_network("172.16.0.0/31"))
        self.assertEqual(info["usable_hosts"], 2)
        self.assertEqual(info["first_usable"], "172.16.0.0")
        self.assertEqual(info["last_usable"], "172.16.0.1")

    def test_bare_ip_is_host_route(self):
        info = describe(parse_network("8.8.8.8"))
        self.assertEqual(info["network"], "8.8.8.8/32")
        self.assertEqual(info["usable_hosts"], 1)
        self.assertFalse(info["is_private"])

    def test_ipv6_has_no_broadcast(self):
        info = describe(parse_network("2001:db8::1/64"))
        self.assertEqual(info["version"], 6)
        self.assertIsNone(info["broadcast_address"])
        self.assertEqual(info["total_addresses"], 2**64)

    def test_binary_view(self):
        info = describe(parse_network("192.168.1.0/24"))
        self.assertEqual(info["netmask_binary"], "11111111.11111111.11111111.00000000")


class HelperTests(unittest.TestCase):
    def test_smallest_prefix(self):
        self.assertEqual(smallest_prefix_for_hosts(254), 24)
        self.assertEqual(smallest_prefix_for_hosts(255), 23)
        self.assertEqual(smallest_prefix_for_hosts(1), 32)
        self.assertEqual(smallest_prefix_for_hosts(2), 31)

    def test_smallest_prefix_rejects_zero(self):
        with self.assertRaises(ValueError):
            smallest_prefix_for_hosts(0)

    def test_contains(self):
        self.assertTrue(contains("192.168.1.0/24", "192.168.1.55"))
        self.assertFalse(contains("192.168.1.0/24", "192.168.2.55"))

    def test_invalid_input_raises(self):
        with self.assertRaises(ValueError):
            parse_network("999.1.1.1/24")


class CliTests(unittest.TestCase):
    def test_cli_ok(self):
        self.assertEqual(main(["192.168.1.10/24"]), 0)

    def test_cli_arabic_and_json(self):
        self.assertEqual(main(["--lang", "ar", "10.0.0.5/8"]), 0)
        self.assertEqual(main(["--json", "10.0.0.5/8"]), 0)

    def test_cli_hosts(self):
        self.assertEqual(main(["--hosts", "500"]), 0)

    def test_cli_contains_exit_codes(self):
        self.assertEqual(main(["192.168.1.0/24", "--contains", "192.168.1.9"]), 0)
        self.assertEqual(main(["192.168.1.0/24", "--contains", "10.0.0.9"]), 1)

    def test_cli_bad_input(self):
        self.assertEqual(main(["not-an-ip"]), 2)


if __name__ == "__main__":
    unittest.main()
