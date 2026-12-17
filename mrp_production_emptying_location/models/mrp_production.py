# Copyright 2025 Berezi Amubieta - AvanzOSC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    def action_emptying_location(self):
        self.ensure_one()
        if self.location_src_id:
            self.move_line_ids.unlink()
            for quant in self.location_src_id.quant_ids.filtered(
                lambda c: c.product_id != self.product_id and c.available_quantity > 0
            ):
                self.env["stock.move"].create(
                    {
                        "product_id": quant.product_id.id,
                        "name": quant.product_id.name,
                        "product_uom": quant.product_id.uom_id.id,
                        "product_uom_qty": quant.available_quantity,
                        "location_id": quant.location_id.id,
                        "location_dest_id": self.production_location_id.id,
                        "company_id": self.company_id.id,
                        "raw_material_production_id": self.id,
                        # En v18, los movimientos de entrada sin "picked" se
                        # cancelan en mrp.production._post_inventory() (que llama
                        # a _action_cancel -> _do_unreserve y borra las lineas),
                        # y stock.move._action_done() descarta las lineas que no
                        # esten marcadas como picked. En v14 bastaba con informar
                        # qty_done; aqui hay que marcar movimiento Y lineas para
                        # que las operaciones detalladas se conserven al validar.
                        "picked": True,
                        "move_line_ids": [
                            (
                                0,
                                0,
                                {
                                    "product_id": quant.product_id.id,
                                    "product_uom_id": quant.product_id.uom_id.id,
                                    "quantity": quant.available_quantity,
                                    "location_id": quant.location_id.id,
                                    "location_dest_id": self.production_location_id.id,
                                    "company_id": self.company_id.id,
                                    "lot_id": quant.lot_id.id,
                                    "production_id": self.id,
                                    "picked": True,
                                },
                            )
                        ],
                    }
                )
            self.action_confirm()
            self.product_qty = sum(self.move_line_ids.mapped("quantity"))
            self.qty_producing = sum(self.move_line_ids.mapped("quantity"))
