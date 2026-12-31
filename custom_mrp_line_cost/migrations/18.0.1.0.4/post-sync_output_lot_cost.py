# Copyright 2026 KLO - HT02764
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Lleva el coste medio a los lotes de salida de las OF ya existentes (HT02764)."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    productions = env["mrp.production"].search(
        [
            ("state", "!=", "cancel"),
            ("lot_producing_id", "!=", False),
            ("average_cost", ">", 0),
        ]
    )
    productions._sync_output_lot_cost()
    env.flush_all()
