// Copyright (c) 2026, M8L8T and contributors
// For license information, please see license.txt

frappe.ui.form.on("Delivery Request", {
	refresh(frm) {
		if (frm.doc.docstatus === 1 && frm.doc.status === "In Transit") {
			frm.add_custom_button(__("Mark as Delivered"), () => {
				frappe.call({
					method: "delivery_tracker.delivery_tracker.doctype.delivery_request.delivery_request.mark_as_delivered",
					args: {
						name: frm.doc.name,
					},
					freeze: true,
					freeze_message: __("Updating status..."),
					callback(r) {
						if (!r.exc) {
							frm.reload_doc();
							frappe.show_alert({
								message: __("Delivery Request marked as Delivered."),
								indicator: "green",
							});
						}
					},
				});
			});
		}
	},
});

frappe.ui.form.on("Delivery Request Item", {
	qty(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},
	rate(frm, cdt, cdn) {
		calculate_row_amount(frm, cdt, cdn);
	},
	items_remove(frm) {
		calculate_total_amount(frm);
	},
});

function calculate_row_amount(frm, cdt, cdn) {
	const row = locals[cdt][cdn];
	const amount = flt(flt(row.qty) * flt(row.rate), precision("amount", row));
	frappe.model.set_value(cdt, cdn, "amount", amount).then(() => {
		calculate_total_amount(frm);
	});
}

function calculate_total_amount(frm) {
	const total = (frm.doc.items || []).reduce((sum, row) => sum + flt(row.amount), 0);
	frm.set_value("total_amount", flt(total, precision("total_amount", frm.doc)));
}
