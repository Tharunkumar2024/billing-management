"""
This module provides async email service for sending invoices.
"""

import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
from app.core.config import env_vars
from app.core.constants import boolean_constants
from app.schemas.billing import BillResponse

logger = logging.getLogger(__name__)


def build_invoice_html(bill: BillResponse) -> str:
    """Build an HTML invoice email body from bill data."""
    items_rows = ""
    for item in bill.items:
        items_rows += f"""
        <tr>
            <td style="border:1px solid #ddd;padding:8px;">{item.product_id}</td>
            <td style="border:1px solid #ddd;padding:8px;">{item.product_name}</td>
            <td style="border:1px solid #ddd;padding:8px;">₹{item.unit_price:.2f}</td>
            <td style="border:1px solid #ddd;padding:8px;">{item.quantity}</td>
            <td style="border:1px solid #ddd;padding:8px;">₹{item.purchase_price:.2f}</td>
            <td style="border:1px solid #ddd;padding:8px;">{item.tax_percentage:.1f}%</td>
            <td style="border:1px solid #ddd;padding:8px;">₹{item.tax_amount:.2f}</td>
            <td style="border:1px solid #ddd;padding:8px;">₹{item.total_price:.2f}</td>
        </tr>
        """

    denom_lines = ""
    if bill.balance_denominations:
        for d in bill.balance_denominations:
            denom_lines += f"<li>₹{int(d.value)}: {d.count}</li>"

    html = f"""
    <html>
    <body style="font-family:Arial,sans-serif;margin:20px;">
        <h2>Invoice - Billing System</h2>
        <p><strong>Customer Email:</strong> {bill.customer_email}</p>
        <p><strong>Bill ID:</strong> #{bill.id}</p>
        <p><strong>Date:</strong> {bill.created_at.strftime('%Y-%m-%d %H:%M') if bill.created_at else 'N/A'}</p>

        <table style="border-collapse:collapse;width:100%;margin:20px 0;">
            <thead>
                <tr style="background:#f4f4f4;">
                    <th style="border:1px solid #ddd;padding:8px;">Product ID</th>
                    <th style="border:1px solid #ddd;padding:8px;">Name</th>
                    <th style="border:1px solid #ddd;padding:8px;">Unit Price</th>
                    <th style="border:1px solid #ddd;padding:8px;">Quantity</th>
                    <th style="border:1px solid #ddd;padding:8px;">Purchase Price</th>
                    <th style="border:1px solid #ddd;padding:8px;">Tax %</th>
                    <th style="border:1px solid #ddd;padding:8px;">Tax Amount</th>
                    <th style="border:1px solid #ddd;padding:8px;">Total Price</th>
                </tr>
            </thead>
            <tbody>
                {items_rows}
            </tbody>
        </table>

        <div style="margin:20px 0;padding:15px;background:#f9f9f9;border-radius:5px;">
            <p><strong>Total price without tax:</strong> ₹{bill.total_without_tax:.2f}</p>
            <p><strong>Total tax payable:</strong> ₹{bill.total_tax:.2f}</p>
            <p><strong>Net price:</strong> ₹{bill.net_price:.2f}</p>
            <p><strong>Rounded net price:</strong> ₹{bill.rounded_net_price:.2f}</p>
            <p><strong>Cash paid:</strong> ₹{bill.cash_paid:.2f}</p>
            <p><strong>Balance payable to customer:</strong> ₹{bill.balance:.2f}</p>
        </div>

        {"<div style='margin:20px 0;'><strong>Balance Denomination:</strong><ul>" + denom_lines + "</ul></div>" if denom_lines else ""}

        <hr>
        <p style="color:#888;font-size:12px;">Thank you for your purchase!</p>
    </body>
    </html>
    """
    return html


async def send_invoice_email(bill: BillResponse) -> None:
    """
    Send invoice email to the customer asynchronously.
    This function is designed to be called as a FastAPI BackgroundTask.
    """
    if env_vars.ENABLE_EMAIL != boolean_constants.TRUE:
        logger.info("Email is disabled. Skipping invoice for bill #%s", bill.id)
        return

    if not env_vars.SMTP_USER or not env_vars.SMTP_PASSWORD:
        logger.warning(
            "SMTP credentials not configured. Skipping email for bill #%s",
            bill.id,
        )
        return

    try:
        message = MIMEMultipart("alternative")
        message["From"] = f"{env_vars.SMTP_FROM_NAME} <{env_vars.SMTP_USER}>"
        message["To"] = bill.customer_email
        message["Subject"] = f"Invoice #{bill.id} - Billing System"

        html_body = build_invoice_html(bill)
        message.attach(MIMEText(html_body, "html"))

        await aiosmtplib.send(
            message,
            hostname=env_vars.SMTP_HOST,
            port=env_vars.SMTP_PORT,
            start_tls=True,
            username=env_vars.SMTP_USER,
            password=env_vars.SMTP_PASSWORD,
        )
        logger.info(
            "Invoice email sent to %s for bill #%s",
            bill.customer_email,
            bill.id,
        )

    except Exception as e:
        logger.error(
            "Failed to send invoice email to %s for bill #%s: %s",
            bill.customer_email,
            bill.id,
            str(e),
        )
