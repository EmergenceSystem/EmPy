#!/usr/bin/env python3
"""
EmPy - Simple client to query the Emergence discovery service (em_disco).
Reads the same configuration as the Erlang emergence modules.

No LLM — raw results from agents, type-aware display.
"""

import json
import requests
import os
import sys
import configparser
import textwrap


# ── Configuration ──────────────────────────────────────────────────

def get_config_path():
    home = os.getenv('HOME')
    if not home:
        appdata = os.getenv('APPDATA')
        if appdata:
            return os.path.join(appdata, 'emergence', 'emergence.conf')
        return None
    if os.name == 'nt':
        return os.path.join(home, 'AppData', 'Roaming', 'emergence', 'emergence.conf')
    return os.path.join(home, '.config', 'emergence', 'emergence.conf')


def get_server_url():
    env_url = os.getenv('server_url')
    if env_url:
        return env_url
    config_path = get_config_path()
    if config_path and os.path.isfile(config_path):
        try:
            config = configparser.ConfigParser()
            config.read(config_path)
            if 'em_disco' in config:
                return config.get('em_disco', 'server_url', fallback='http://localhost:8080')
        except Exception:
            pass
    return 'http://localhost:8080'


# ── Query ──────────────────────────────────────────────────────────

def query(search):
    server_url = get_server_url()
    url        = f"{server_url}/query"
    payload    = json.dumps({"value": search})

    print(f"\n[empy] querying: {search}\n")

    try:
        response = requests.post(url, data=payload,
                                 headers={"content-type": "application/json"},
                                 timeout=15)
        if response.status_code == 200:
            handle_response(response.text)
        else:
            print(f"Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"Failed to connect to {server_url}: {e}")


# ── Response handling ──────────────────────────────────────────────

def handle_response(body):
    try:
        data = json.loads(body)
        if isinstance(data, dict) and "embryo_list" in data:
            embryos = data["embryo_list"]
            if not embryos:
                print("  (no results)\n")
                return
            for embryo in embryos:
                print_embryo(embryo)
            print(f"[empy] {len(embryos)} result(s)")
        else:
            print(body.strip())
    except Exception:
        print(body.strip())


def print_embryo(embryo):
    props = embryo.get("properties", embryo)
    kind  = embryo.get("type", "result")

    url    = props.get("url")
    title  = props.get("title") or props.get("label") or props.get("domain")
    resume = props.get("resume") or props.get("value") or props.get("description")
    ips    = props.get("ips")

    # ── DNS result ──────────────────────────────────────────────────
    if ips:
        print(f"  [{kind.upper()}]  {title or '?'}")
        print(f"  {'  '.join(ips)}")
        if resume:
            print(f"  {resume}")
        print()
        return

    # ── Web result ──────────────────────────────────────────────────
    if url:
        # If title is meaningful (not just the URL or a hostname fragment)
        has_title = title and title != url
        if has_title:
            print(f"  {title}")
        print(f"  {url}")
        if resume:
            for line in textwrap.wrap(resume, width=80):
                print(f"    {line}")
        print()
        return

    # ── Generic result ──────────────────────────────────────────────
    if title:
        print(f"  [{kind.upper()}]  {title}")
    if resume:
        for line in textwrap.wrap(resume, width=80):
            print(f"    {line}")
    print()


# ── Entry point ────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) > 1:
        query(" ".join(sys.argv[1:]))
    else:
        print("Usage: python EmPy.py \"search query\"")
