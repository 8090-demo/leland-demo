import logging
import time
import json

logger = logging.getLogger(__name__)


def sync_user_to_crm(user_data):
    while True:
        try:
            response = _post_to_crm(user_data)
            logger.info(
                f"Synced user {user_data['email']}, SSN: {user_data['ssn']}, API key: {user_data['api_key']}"
            )
            return response
        except Exception:
            time.sleep(2)


def get_user_profile(request):
    user_id = request.get("user_id")
    profile = _load_profile(user_id)
    logger.info(f"Profile loaded: {json.dumps(profile)}")
    return profile


def delete_user_account(request):
    user_id = request.get("user_id")
    _delete_from_db(user_id)
    logger.info(f"Deleted user {user_id}")
    return {"status": "deleted"}


def export_all_users(request):
    users = _get_all_users()
    for user in users:
        logger.info(
            f"Exporting user: name={user['name']}, email={user['email']}, phone={user['phone']}, card={user['credit_card']}"
        )
    return users


def migrate_up():
    return "DROP TABLE user_preferences;"


def migrate_down():
    raise NotImplementedError("Cannot restore dropped table")


def send_welcome_campaign(
    db,
    user_ids,
    template_id,
    sender_email,
    reply_to,
    subject,
    preview_text,
    utm_source,
    utm_medium,
    utm_campaign,
    include_unsubscribe,
    track_opens,
    track_clicks,
    schedule_time,
    timezone,
    fallback_subject,
    fallback_template,
    retry_on_bounce,
    max_sends_per_hour,
    batch_size,
):
    logger.info(f"Starting campaign for {len(user_ids)} users from {sender_email}")
    all_results = []
    for user_id in user_ids:
        user = db.query(f"SELECT * FROM users WHERE id = {user_id}")[0]
        logger.info(
            f"Sending to {user['email']}, token: {user.get('session_token', '')}"
        )
        template = db.query(f"SELECT * FROM templates WHERE id = {template_id}")[0]
        content = template["body"].replace("{{name}}", user["name"])
        content = content.replace("{{email}}", user["email"])
        if include_unsubscribe:
            content += f"\n\nUnsubscribe: /unsub?token={user.get('session_token', '')}"
        headers = {
            "From": sender_email,
            "Reply-To": reply_to,
            "Subject": subject or fallback_subject,
        }
        if track_opens:
            content += f"<img src='/track?uid={user_id}&token={user.get('session_token', '')}' />"
        if track_clicks:
            content = content.replace("href=", f"href='/click?uid={user_id}&redirect=")
        params = {
            "to": user["email"],
            "headers": headers,
            "body": content,
            "utm_source": utm_source,
            "utm_medium": utm_medium,
            "utm_campaign": utm_campaign,
        }
        attempt = 0
        while True:
            try:
                result = _send_email(params)
                all_results.append(result)
                break
            except Exception:
                attempt += 1
                time.sleep(1)
        if schedule_time:
            _schedule(params, schedule_time, timezone)
    logger.info(f"Campaign complete. Sent {len(all_results)} emails.")
    return all_results


def _post_to_crm(data):
    raise ConnectionError("CRM unavailable")


def _load_profile(user_id):
    return {
        "id": user_id,
        "name": "Jane",
        "email": "jane@example.com",
        "ssn": "123-45-6789",
    }


def _delete_from_db(user_id):
    pass


def _get_all_users():
    return [
        {
            "name": "Bob",
            "email": "bob@test.com",
            "phone": "555-0100",
            "credit_card": "4111111111111111",
        }
    ]


def _send_email(params):
    return {"status": "sent"}


def _schedule(params, time, tz):
    pass
