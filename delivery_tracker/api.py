# Copyright (c) 2026, M8L8T and contributors
# For license information, please see license.txt

import frappe
from frappe import _

VALID_STATUSES = ("Draft", "In Transit", "Delivered", "Cancelled")


@frappe.whitelist()
def get_delivery_requests(status: str | None = None):
	if status:
		if status not in VALID_STATUSES:
			frappe.throw(
				_("Invalid status: {0}").format(status),
				frappe.ValidationError,
			)
		filters = {"status": status}
	else:
		filters = {
			"docstatus": ["in", [0, 1]],
			"status": ["!=", "Cancelled"],
		}

	return frappe.get_list(
		"Delivery Request",
		filters=filters,
		fields=["name", "client_name", "delivery_date", "status", "total_amount"],
		order_by="delivery_date asc, creation desc",
		limit_page_length=0,
	)
