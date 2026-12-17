# Copyright (c) 2026, M8L8T and contributors
# For license information, please see license.txt

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, today

from delivery_tracker.api import get_delivery_requests
from delivery_tracker.delivery_tracker.doctype.delivery_request.delivery_request import (
	mark_as_delivered,
)


class TestDeliveryRequest(FrappeTestCase):
	def _make_request(self, **overrides):
		data = {
			"doctype": "Delivery Request",
			"client_name": "Test Client LLC",
			"delivery_date": add_days(today(), 1),
			"items": [
				{"item_name": "Standard Box", "qty": 2, "rate": 50},
			],
		}
		data.update(overrides)
		return frappe.get_doc(data)

	def test_totals_calculation(self):
		doc = self._make_request(
			items=[
				{"item_name": "Pallet A", "qty": 2.5, "rate": 100},
				{"item_name": "Crate B", "qty": 3, "rate": 49.99},
			]
		).insert()

		self.assertEqual(doc.status, "Draft")
		self.assertAlmostEqual(doc.items[0].amount, 250.0, places=2)
		self.assertAlmostEqual(doc.items[1].amount, 149.97, places=2)
		self.assertAlmostEqual(doc.total_amount, 399.97, places=2)

	def test_past_delivery_date_validation(self):
		doc = self._make_request(delivery_date=add_days(today(), -1))
		with self.assertRaises(frappe.ValidationError):
			doc.insert()

	def test_item_qty_and_rate_validation(self):
		for invalid_item in (
			{"item_name": "Zero Qty", "qty": 0, "rate": 10},
			{"item_name": "Negative Qty", "qty": -2, "rate": 10},
			{"item_name": "Negative Rate", "qty": 2, "rate": -5},
		):
			doc = self._make_request(items=[invalid_item])
			with self.assertRaises(frappe.ValidationError):
				doc.insert()

		free_doc = self._make_request(
			items=[{"item_name": "Sample", "qty": 1, "rate": 0}]
		).insert()
		self.assertEqual(free_doc.items[0].amount, 0)
		self.assertEqual(free_doc.total_amount, 0)

	def test_status_lifecycle(self):
		doc = self._make_request().insert()
		self.assertEqual(doc.status, "Draft")

		with self.assertRaises(frappe.ValidationError):
			mark_as_delivered(doc.name)

		doc.submit()
		doc.reload()
		self.assertEqual(doc.status, "In Transit")

		res = mark_as_delivered(doc.name)
		self.assertEqual(res["status"], "Delivered")
		doc.reload()
		self.assertEqual(doc.status, "Delivered")

		with self.assertRaises(frappe.ValidationError):
			mark_as_delivered(doc.name)

		cancelled_doc = self._make_request().insert()
		cancelled_doc.submit()
		cancelled_doc.cancel()
		cancelled_doc.reload()
		self.assertEqual(cancelled_doc.status, "Cancelled")

	def test_get_delivery_requests_api(self):
		draft_doc = self._make_request(client_name="Draft Client").insert()

		in_transit_doc = self._make_request(client_name="Transit Client").insert()
		in_transit_doc.submit()

		delivered_doc = self._make_request(client_name="Delivered Client").insert()
		delivered_doc.submit()
		mark_as_delivered(delivered_doc.name)

		cancelled_doc = self._make_request(client_name="Cancelled Client").insert()
		cancelled_doc.submit()
		cancelled_doc.cancel()

		active_by_name = {row["name"]: row for row in get_delivery_requests()}

		self.assertIn(draft_doc.name, active_by_name)
		self.assertIn(in_transit_doc.name, active_by_name)
		self.assertIn(delivered_doc.name, active_by_name)
		self.assertNotIn(cancelled_doc.name, active_by_name)

		expected_fields = {"name", "client_name", "delivery_date", "status", "total_amount"}
		self.assertEqual(set(active_by_name[draft_doc.name].keys()), expected_fields)

		in_transit_names = {row["name"] for row in get_delivery_requests(status="In Transit")}
		self.assertIn(in_transit_doc.name, in_transit_names)
		self.assertNotIn(draft_doc.name, in_transit_names)
		self.assertNotIn(delivered_doc.name, in_transit_names)
		self.assertNotIn(cancelled_doc.name, in_transit_names)

		cancelled_names = {row["name"] for row in get_delivery_requests(status="Cancelled")}
		self.assertIn(cancelled_doc.name, cancelled_names)
		self.assertNotIn(draft_doc.name, cancelled_names)

		with self.assertRaises(frappe.ValidationError):
			get_delivery_requests(status="Unknown")
