"""Exercise the deployed web UI in two isolated browsers using a synthetic Auth and REST service."""
import base64
import json
import sys
import time
from uuid import uuid4

from playwright.sync_api import sync_playwright


def check(site, supabase):
    owner = str(uuid4())
    account = {"id": owner, "aud": "authenticated", "role": "authenticated", "email": "qa@example.test",
               "email_confirmed_at": "2026-01-01T00:00:00Z", "app_metadata": {}, "user_metadata": {},
               "created_at":"2026-01-01T00:00:00Z", "updated_at":"2026-01-01T00:00:00Z", "identities":[]}
    def encode(data):
        return base64.urlsafe_b64encode(json.dumps(data).encode()).decode().rstrip("=")
    jwt = ".".join([encode({"alg":"HS256","typ":"JWT"}), encode({"sub":owner,"role":"authenticated",
        "exp":int(time.time())+3600, "iat":int(time.time())}), "c2ln"])
    row = None
    offline = False
    def respond(route):
        nonlocal row
        request = route.request
        headers = {"Access-Control-Allow-Origin":site.rstrip("/"), "Access-Control-Allow-Headers":"*",
                   "Access-Control-Allow-Methods":"GET,POST,PATCH,DELETE,OPTIONS", "Content-Type":"application/json"}
        def reply(data, status=200):
            route.fulfill(status=status, headers=headers, body=json.dumps(data))
        path = request.url.split("?",1)[0].removeprefix(supabase)
        if request.method == "OPTIONS":
            reply({})
        elif path == "/auth/v1/token":
            reply({"access_token":jwt,"refresh_token":"synthetic-refresh","token_type":"bearer",
                   "expires_in":3600,"user":account})
        elif path == "/auth/v1/logout":
            reply({})
        elif path == "/rest/v1/nexaplyx_workspaces":
            reply([row] if row else [])
        elif path in ("/rest/v1/nexaplyx_devices", "/rest/v1/nexaplyx_tasks"):
            reply([])
        elif path == "/rest/v1/rpc/nexaplyx_save_workspace":
            if offline:
                route.abort()
                return
            body = request.post_data_json
            revision = row["revision"] if row else 0
            if body["expected_revision"] != revision:
                reply({"code":"40001","message":"Workspace revision conflict"},409)
                return
            row = {"change_id":body["mutation"], "revision":revision+1, "envelope":body["encrypted"]}
            reply(revision+1)
        else:
            reply({"message":"Unexpected synthetic service route"},404)

    with sync_playwright() as p, p.chromium.launch() as browser:
        def open_account():
            context = browser.new_context(service_workers="block")
            context.route(supabase + "/**", respond)
            tab = context.new_page()
            tab.goto(site, wait_until="domcontentloaded")
            tab.get_by_text("Account and encrypted sync",exact=True).click()
            tab.get_by_label("Account email").fill(account["email"])
            tab.get_by_label("Account password").fill("local-test-password")
            tab.get_by_label("Sync passphrase").fill("local-test-sync-passphrase")
            tab.get_by_role("button",name="Sign in and unlock").click()
            tab.get_by_role("button",name="Sync now").wait_for()
            return tab

        first = open_account()
        first.get_by_label("Full name").fill("QA Candidate")
        first.get_by_label("Email",exact=True).fill(account["email"])
        first.get_by_label("Experience and skills").fill("Private QA experience")
        first.get_by_role("button",name="Save profile").click()
        first.get_by_text("Synced to your account · revision 1",exact=True).wait_for()
        second = open_account()
        assert second.get_by_label("Full name").input_value() == "QA Candidate"
        offline = True
        first.get_by_label("Full name").fill("QA offline edit")
        first.get_by_role("button",name="Save profile").click()
        first.get_by_text("Changes are encrypted on this device and waiting to sync.").wait_for()
        saved = first.evaluate("JSON.stringify(localStorage)")
        assert "nexaplyx-outbox" in saved and "QA offline edit" not in saved and "Private QA experience" not in saved
        offline = False
        first.get_by_role("button",name="Sync now").click()
        first.get_by_text("Synced to your account · revision 2",exact=True).wait_for()
        second.get_by_label("Full name").fill("QA second edit")
        second.get_by_role("button",name="Save profile").click()
        second.get_by_role("button",name="Replace device edits with cloud copy").click()
        second.get_by_text("Loaded cloud revision 2.").wait_for()
        assert second.get_by_label("Full name").input_value() == "QA offline edit"
        assert "QA offline edit" not in json.dumps(row)
        second.get_by_role("button",name="Lock and sign out").click()
        second.get_by_text("Account workspace locked.").wait_for()
        assert second.get_by_label("Full name").input_value() == ""
        print("Two-browser unlock, encrypted offline edits, conflict resolution and sign-out passed.")


if __name__ == "__main__":
    check(sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/"))
