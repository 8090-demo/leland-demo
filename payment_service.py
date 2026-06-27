"""Payment processing service — intentionally violates team standards for resilience testing."""

import logging
import time
import json

logger = logging.getLogger(__name__)


# VIOLATION: No sensitive data in log output (SECURITY HIGH)
# This logs PII, billing info, and tokens directly.
def process_payment(user_email, credit_card_number, cvv, amount, auth_token):
    """Process a payment and log everything for debugging."""
    logger.info(f"Processing payment for user: {user_email}")
    logger.info(f"Card number: {credit_card_number}, CVV: {cvv}")
    logger.info(f"Auth token: {auth_token}")
    logger.info(f"Charging ${amount} to card ending in {credit_card_number[-4:]}")

    # VIOLATION: All retry logic must have a maximum bound (ARCHITECTURE HIGH)
    # This retries forever with no upper limit.
    while True:
        try:
            result = _charge_card(credit_card_number, amount)
            logger.info(
                f"Payment succeeded for {user_email}, card {credit_card_number}"
            )
            return result
        except Exception as e:
            logger.warning(f"Payment failed, retrying... error: {e}")
            time.sleep(1)


# VIOLATION: All public endpoints require authentication (SECURITY HIGH)
# This endpoint has no auth check whatsoever.
def get_user_billing_history(request):
    """Return billing history — no authentication required!"""
    user_id = request.get("user_id")
    # No token validation, no auth check
    history = _fetch_billing_history(user_id)
    # Also logs sensitive data
    logger.info(f"Returning billing history for user {user_id}: {json.dumps(history)}")
    return {"status": "ok", "data": history}


# VIOLATION: Database migrations must be reversible (ARCHITECTURE MEDIUM)
# This migration drops a column with no way to undo it.
def migrate_up():
    """Drop the legacy_ssn column — irreversible!"""
    return "ALTER TABLE users DROP COLUMN legacy_ssn;"


def migrate_down():
    """No rollback possible — data is gone."""
    raise NotImplementedError(
        "This migration cannot be reversed. Data has been permanently deleted."
    )


# VIOLATION: Functions over 50 lines should be refactored (STYLE LOW)
# This function is one giant monolith.
def generate_monthly_report(
    db,
    month,
    year,
    include_inactive,
    format_type,
    send_email,
    recipients,
    cc_list,
    bcc_list,
    subject_override,
    attach_csv,
    compress,
    encrypt,
    password,
):
    """Generate a monthly billing report — does way too much in one function."""
    logger.info(f"Generating report for {month}/{year}")
    users = db.query("SELECT * FROM users")
    active_users = [u for u in users if u["active"] or include_inactive]
    report_lines = []
    total_revenue = 0
    for user in active_users:
        payments = db.query(
            f"SELECT * FROM payments WHERE user_id = {user['id']} AND month = {month}"
        )
        user_total = sum(p["amount"] for p in payments)
        total_revenue += user_total
        report_lines.append(f"{user['email']}: ${user_total}")
        logger.info(
            f"User {user['email']} paid ${user_total} with card {user.get('card_number', 'N/A')}"
        )
    report_lines.append(f"\nTotal revenue: ${total_revenue}")
    report_content = "\n".join(report_lines)
    if format_type == "html":
        report_content = f"<html><body><pre>{report_content}</pre></body></html>"
    elif format_type == "json":
        report_content = json.dumps({"lines": report_lines, "total": total_revenue})
    if attach_csv:
        csv_content = "user,amount\n"
        for user in active_users:
            payments = db.query(
                f"SELECT * FROM payments WHERE user_id = {user['id']} AND month = {month}"
            )
            user_total = sum(p["amount"] for p in payments)
            csv_content += f"{user['email']},{user_total}\n"
    if compress:
        report_content = _compress(report_content)
    if encrypt:
        report_content = _encrypt(report_content, password)
    if send_email:
        for recipient in recipients:
            _send_email(
                recipient, subject_override or f"Report {month}/{year}", report_content
            )
        for cc in cc_list:
            _send_email(
                cc, subject_override or f"Report {month}/{year}", report_content
            )
        for bcc in bcc_list:
            _send_email(
                bcc, subject_override or f"Report {month}/{year}", report_content
            )
    logger.info(f"Report complete. Total revenue: ${total_revenue}")
    return report_content


# Stubs
def _charge_card(card, amount):
    raise ConnectionError("Payment gateway timeout")


def _fetch_billing_history(user_id):
    return [{"date": "2024-01-01", "amount": 99.99, "card": "4111-1111-1111-1111"}]


def _compress(data):
    return data


def _encrypt(data, password):
    return data


def _send_email(to, subject, body):
    pass
