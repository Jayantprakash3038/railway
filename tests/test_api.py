import unittest
from railway_x.api_client import RailwayAPIClient

class TestRailwayAPI(unittest.TestCase):
    def setUp(self):
        # Instantiate in default mock mode
        self.client = RailwayAPIClient(mode="MOCK")

    def test_pnr_status(self):
        # Test seeded PNR
        res = self.client.get_pnr_status("9876543210")
        self.assertIsNotNone(res)
        self.assertEqual(res["train_number"], "12952")
        self.assertEqual(len(res["passengers"]), 2)
        
        # Test dynamic PNR generation
        res_dyn = self.client.get_pnr_status("1234567890")
        self.assertIsNotNone(res_dyn)
        self.assertEqual(res_dyn["pnr"], "1234567890")

    def test_live_train_status(self):
        res = self.client.get_live_train_status("22436")
        self.assertIsNotNone(res)
        self.assertEqual(res["train_number"], "22436")
        self.assertTrue(len(res["timeline"]) > 0)

    def test_seats_availability(self):
        res = self.client.check_seat_availability("12952", "2026-07-15", "1A", "NDLS", "BCT")
        self.assertIsNotNone(res)
        self.assertEqual(res["train_number"], "12952")
        self.assertIn("confirmation_probability", res)

    def test_fare_calculator(self):
        res = self.client.calculate_fare("22436", "CC", "2")
        self.assertIsNotNone(res)
        self.assertEqual(res["passenger_count"], 2)
        self.assertTrue(res["total_fare"] > 0)

if __name__ == '__main__':
    unittest.main()
