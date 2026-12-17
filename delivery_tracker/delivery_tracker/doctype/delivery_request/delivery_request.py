# Copyright (c) 2026, M8L8T and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate, today


class DeliveryRequest(Document):
	def validate(self):
		self.validate_delivery_date()
		self.validate_items()
		self.calculate_totals()

	def validate_delivery_date(self):
		if self.delivery_date and getdate(self.delivery_date) < getdate(today()):
			frappe.throw(_("Delivery Date cannot be earlier than today."))

	def validate_items(self):
		if not self.items:
			frappe.throw(_("Items table cannot be empty."))

		for idx, row in enumerate(self.items, start=1):
			row_num = row.idx or idx
			if flt(row.qty) <= 0:
				frappe.throw(_("Row #{0}: Quantity must be greater than 0.").format(row_num))
			if flt(row.rate) < 0:
				frappe.throw(_("Row #{0}: Rate cannot be negative.").format(row_num))

	def calculate_totals(self):
		total = 0.0
		for row in self.items:
			row.amount = flt(flt(row.qty) * flt(row.rate), row.precision("amount"))
			total += row.amount
		self.total_amount = flt(total, self.precision("total_amount"))

	def on_submit(self):
		self.db_set("status", "In Transit")

	def on_cancel(self):
		self.db_set("status", "Cancelled")


@frappe.whitelist()
def mark_as_delivered(name: str):
	doc = frappe.get_doc("Delivery Request", name)
	doc.check_permission("write")

	if doc.docstatus != 1:
		frappe.throw(_("Only submitted Delivery Requests can be marked as Delivered."))

	if doc.status != "In Transit":
		frappe.throw(_("Only Delivery Requests in 'In Transit' status can be marked as Delivered."))

	doc.db_set("status", "Delivered")
	return {"name": doc.name, "status": doc.status}
