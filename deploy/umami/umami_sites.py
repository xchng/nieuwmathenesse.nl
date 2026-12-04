#!/usr/bin/env python3
"""Put every hosted site into Umami and give office.rawfootage.nl read-only access.

Run on the VPS (stdlib only). It asks for the Umami admin login once and then, idempotently:
  1. makes sure the team "RAW Footage hosting" exists;
  2. makes sure every domain in sites.txt (plus nieuwmathenesse.nl) has a website in that team
     (new ones are created there, existing ones are moved into it);
  3. makes sure a view-only user "office" exists and is a team-view-only member, and creates an API key
     for it (only when --api-key-file does not exist yet);
  4. writes the nginx map that turns a hostname into its Umami <script> tag.

Nothing secret is printed. The office API key is written to --api-key-file (mode 600); the office user's
password is random and thrown away, the API key is all the office app needs.
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import secrets
import sys
import urllib.error
import urllib.request

TEAM_NAME = "RAW Footage hosting"
OFFICE_USER = "office"
ALWAYS = ["nieuwmathenesse.nl"]  # has its own first-party tag, only moved into the team
NO_INJECT = {"nieuwmathenesse.nl"}


class Api:
    def __init__(self, base: str, token: str = ""):
        self.base, self.token = base.rstrip("/"), token

    def call(self, method: str, path: str, body: dict | None = None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300]
            raise SystemExit(f"Umami {method} {path} -> HTTP {e.code}: {detail}") from None

    def try_call(self, method: str, path: str, body: dict | None = None):
        try:
            return self.call(method, path, body), None
        except SystemExit as e:
            return None, str(e)


def items(res) -> list:
    if isinstance(res, list):
        return res
    if isinstance(res, dict):
        return res.get("data") or []
    return []


def login(base: str, username: str, password: str) -> Api:
    res = Api(base).call("POST", "/api/auth/login", {"username": username, "password": password})
    if res.get("requiresTwoFactor"):
        raise SystemExit("This account uses two-factor login; run with an admin account without 2FA, "
                         "or create the websites in the Umami UI.")
    return Api(base, res["token"])


def ensure_team(api: Api) -> str:
    for t in items(api.call("GET", "/api/teams?pageSize=200")):
        if t.get("name") == TEAM_NAME:
            return t["id"]
    res = api.call("POST", "/api/teams", {"name": TEAM_NAME})
    team = res[0] if isinstance(res, list) else res
    print(f"team created: {TEAM_NAME}")
    return team["id"]


def ensure_websites(api: Api, team_id: str, domains: list[str]) -> dict[str, str]:
    existing = {}
    for w in items(api.call("GET", "/api/websites?includeTeams=true&pageSize=500")):
        d = (w.get("domain") or "").lower().removeprefix("www.")
        if d and not w.get("deletedAt"):
            existing.setdefault(d, w)
    ids = {}
    for d in domains:
        w = existing.get(d)
        if not w:
            w = api.call("POST", "/api/websites", {"name": d, "domain": d, "teamId": team_id})
            print(f"website created: {d}")
        elif w.get("teamId") != team_id:
            api.call("POST", f"/api/websites/{w['id']}/transfer", {"teamId": team_id})
            print(f"website moved into team: {d}")
        else:
            print(f"website ok: {d}")
        ids[d] = w["id"]
    return ids


def ensure_office(api: Api, base: str, team_id: str, key_file: str) -> None:
    password = secrets.token_urlsafe(24)
    created, err = api.try_call("POST", "/api/users",
                                {"username": OFFICE_USER, "password": password, "role": "view-only"})
    if created:
        user_id = created["id"]
        print("user created: office (view-only)")
    else:
        if "already exists" not in (err or ""):
            raise SystemExit(err)
        found = [u for u in items(api.call("GET", f"/api/admin/users?search={OFFICE_USER}&pageSize=50"))
                 if u.get("username") == OFFICE_USER]
        if not found:
            raise SystemExit("user 'office' exists but could not be found via /api/admin/users")
        user_id = found[0]["id"]
        if os.path.exists(key_file):
            print("user ok: office")
        else:  # we need to log in as office to create a key: give it a fresh random password
            api.call("POST", f"/api/users/{user_id}", {"password": password})
    members = items(api.call("GET", f"/api/teams/{team_id}/users?pageSize=200"))
    if not any((m.get("userId") or (m.get("user") or {}).get("id")) == user_id for m in members):
        api.call("POST", f"/api/teams/{team_id}/users", {"userId": user_id, "role": "team-view-only"})
        print("office added to team (view-only)")
    if os.path.exists(key_file):
        return
    office = login(base, OFFICE_USER, password)
    key = office.call("POST", "/api/me/api-keys", {"name": "office.rawfootage.nl"})["key"]
    fd = os.open(key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(key + "\n")
    print(f"API key for office written to {key_file}")


def write_map(ids: dict[str, str], script_url: str, path: str) -> None:
    lines = ["# Generated by deploy/umami/umami_sites.py: hostname -> Umami tracker tag (injected by sub_filter).",
             "map $host $umami_tag {", '    default "";']
    for d, wid in sorted(ids.items()):
        if d in NO_INJECT:
            continue
        rx = d.replace(".", r"\.")
        tag = f'<script defer src="{script_url}" data-website-id="{wid}" data-do-not-track="true"></script>'
        lines.append(f"    ~^(www\\.)?{rx}$ '{tag}';")
    lines.append("}")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"nginx map written: {path} ({len(lines) - 4} sites)")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--api", default="http://127.0.0.1:3010")
    p.add_argument("--sites", required=True)
    p.add_argument("--script-url", default="https://stats.rawfootage.nl/script.js")
    p.add_argument("--map-out", required=True)
    p.add_argument("--api-key-file", required=True)
    a = p.parse_args()
    domains = [ln.strip().lower() for ln in open(a.sites) if ln.strip() and not ln.startswith("#")]
    domains += [d for d in ALWAYS if d not in domains]
    print("Umami admin login (the account you use on stats.nieuwmathenesse.nl)")
    user = input("username: ").strip()
    pw = getpass.getpass("password: ")
    api = login(a.api, user, pw)
    team = ensure_team(api)
    ids = ensure_websites(api, team, domains)
    ensure_office(api, a.api, team, a.api_key_file)
    write_map(ids, a.script_url, a.map_out)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
