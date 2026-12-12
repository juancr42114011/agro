# -*- coding: utf-8 -*-

from odoo import api, fields, models

class AccountMove(models.Model):
    _inherit = "account.move"
    
    def set_diario_metodopago(self):
        for record in self:
            if record.company_id.id == 1: #La empresa es Importaciones Generales, S. A.
                factura_credito = False
                if not record.invoice_payment_term_id or record.invoice_payment_term_id.id == self.env.ref('account.account_payment_term_immediate').id:
                    record.journal_id = 29  #Factura Contado Mobiliario y Suministros
                else:
                    record.journal_id = 96 #Factura Cambiaria
                    factura_credito = True
                
                for line in record.invoice_line_ids:
                    if line.product_id.categ_id.verificarCategoria('agro.producto_categoria_1'):
                        if factura_credito:
                            record.journal_id = self.env.ref('agro.sale_fa_ve_al_nu_ca').id
                        else:
                            record.journal_id = self.env.ref('agro.sale_fa_ve_al_nu_co').id
                        continue
            
            defaults = self.env['ir.default'].with_company(record.company_id)._get_model_defaults('account.move')
            if defaults and 'journal_id' in defaults:
                record.journal_id = defaults.get('journal_id')

    @api.onchange('invoice_payment_term_id')
    def _onchange_invoice_payment_term_id(self):
        self.set_diario_metodopago()

class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    def _compute_analytic_distribution(self):
        """Si la línea de producto queda sin distribución analítica (ni modelos de
        distribución ni otra regla estándar la llenaron), usar la cuenta analítica
        configurada en la categoría del producto al 100 %.

        Se mantienen las dependencias estándar (account_id, partner_id, product_id).
        analytic_account_id de la categoría es company_dependent: se lee con la
        empresa de la línea.
        """
        super()._compute_analytic_distribution()
        for line in self:
            if line.analytic_distribution or line.display_type != 'product' or not line.product_id:
                continue
            categoria = line.product_id.categ_id.with_company(line.company_id)
            cuenta = categoria.analytic_account_id
            # La cuenta debe ser compartida o de la empresa (o una empresa padre) de la línea
            if cuenta and (not cuenta.company_id or cuenta.company_id in line.company_id.parent_ids):
                line.analytic_distribution = {str(cuenta.id): 100}


